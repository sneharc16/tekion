import io
import json
import time
from pathlib import Path
import httpx
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from apps.api.app.adapters import vision
from apps.api.app.ml.signing import signature, authenticated
from apps.api.app.main import app, _sign_session
from apps.api.app.store import engine, all_records

FIXTURE = Path(__file__).parent / "fixtures/vision/health.json"


def test_hmac_bound_to_timestamp_body_and_secret():
    stamp = "1000"
    body = b"image"
    secret = "x" * 32
    sig = signature(secret, stamp, body)
    assert authenticated(secret, stamp, sig, body, clock=1300)
    assert not authenticated(secret, stamp, sig, body, clock=1301)
    assert not authenticated(secret, stamp, sig, b"other", clock=1000)
    assert not authenticated(secret, "nan", sig, body, clock=1000)
    assert not authenticated("short", stamp, sig, body, clock=1000)


def test_service_signing_and_local_revalidation(monkeypatch, tmp_path):
    path = tmp_path / "a.jpg"
    path.write_bytes(b"synthetic image")
    monkeypatch.setenv("DATA_MODE", "live")
    monkeypatch.setenv("VISION_PROVIDER", "service")
    monkeypatch.setenv("VISION_SERVICE_URL", "https://team.test")
    monkeypatch.setenv("VISION_SERVICE_SECRET", "x" * 32)

    def respond(req):
        assert authenticated(
            "x" * 32, req.headers["X-VV-Timestamp"], req.headers["X-VV-Signature"], req.content
        )
        raw = json.loads(FIXTURE.read_text())
        raw["candidate"] = {"measurement": "health", "value": 100}
        return httpx.Response(200, json=raw)

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        result = vision.analyze(path, client=client)
    assert result["candidate"]["value"] == 92
    assert result["provenance"]["input_id"] and result["provenance"]["artifact_sha256"]


def test_fixture_never_contacts_service_and_none_stays_manual(monkeypatch, tmp_path):
    path = tmp_path / "image.jpg"
    path.write_bytes(b"x")
    monkeypatch.setenv("DATA_MODE", "fixture")
    monkeypatch.setenv("VISION_PROVIDER", "service")

    def forbidden(req):
        raise AssertionError("Fixture mode attempted network")

    with httpx.Client(transport=httpx.MockTransport(forbidden)) as client:
        assert vision.analyze(path, client=client)["status"] == "unavailable"
    monkeypatch.setenv("VISION_PROVIDER", "none")
    assert vision.analyze(path)["candidate"]["value"] is None


def test_auto_fallback_and_invalid_geometry(monkeypatch, tmp_path):
    path = tmp_path / "image.jpg"
    path.write_bytes(b"x")
    monkeypatch.setenv("VISION_PROVIDER", "auto")
    monkeypatch.setattr(vision, "inprocess", lambda p: (_ for _ in ()).throw(ValueError("missing")))
    monkeypatch.setattr(vision, "local_text", lambda p, provider: json.loads(FIXTURE.read_text()))
    result = vision.analyze(path)
    assert result["provider"] == "native" and len(result["attempts"]) == 2
    raw = {"ocr": [{"text": "SOH 92%", "score": 1, "bbox": [0, 0, 2, 1]}]}
    with pytest.raises(ValueError):
        vision.normalize(raw, "service", "id", [])


def test_analysis_scope_legacy_shape_audit_and_retry(monkeypatch):
    monkeypatch.setattr(
        vision,
        "analyze",
        lambda path, input_id: vision.normalize(
            json.loads(FIXTURE.read_text()), "mock-test-only", input_id, []
        ),
    )
    c = TestClient(app)
    c.post("/api/session", json={"role": "technician"})
    b = io.BytesIO()
    Image.new("RGB", (30, 30), "green").save(b, format="PNG")
    uploaded = c.post(
        "/api/uploads", files={"file": ("sample.png", b.getvalue(), "image/png")}
    ).json()
    base = "/api/attachments/" + uploaded["id"]
    before = c.get("/api/vehicles/1").json()["assessment"]
    response = c.post(base + "/analyze", json={"operation_id": "vision-idempotent-1"})
    assert response.status_code == 200, response.text
    assert response.json()["fields"][0]["value"] == 92
    assert (
        c.post(base + "/analyze", json={"operation_id": "vision-idempotent-1"}).json()
        == response.json()
    )
    assert c.get(base + "/analysis").json() == response.json()
    legacy = c.post(base + "/extract").json()
    assert set(legacy) == {
        "status",
        "transcript",
        "measurement",
        "value",
        "date",
        "odometer",
        "unit",
        "detected_vin",
        "review_flags",
        "message",
        "confidence",
    }
    assert c.get("/api/vehicles/1").json()["assessment"] == before
    with Session(engine) as s:
        assert any(
            a["action"] == "VoltLens analysis requested; no reading confirmed"
            for a in all_records(s, "audit")
        )
    c.post("/api/session", json={"role": "sales"})
    for suffix in ("/extract", "/analyze"):
        assert c.post(base + suffix, json={}).status_code == 403
    assert c.get(base + "/analysis").status_code == 403
    other = TestClient(app)
    other.cookies.set(
        "bt_session",
        _sign_session({"role": "manager", "dealer": "other", "expires_at": time.time() + 100}),
    )
    assert other.get(base + "/analysis").status_code == 404


def test_barcode_vin_is_revalidated_and_context_is_typed():
    raw = {"ocr": [], "vin": {"values": ["1M8GDM9AXKP042788"]}}
    assert (
        vision.normalize(raw, "service", "id", [])["candidate"]["detected_vin"]
        == "1M8GDM9AXKP042788"
    )
    raw["vin"]["values"] = ["1M8GDM9A0KP042788"]
    assert vision.normalize(raw, "service", "id", [])["candidate"]["detected_vin"] is None
    for context in ({"quality": {"messages": [42]}}, {"scene": {"label": ["charge_screen"]}}):
        with pytest.raises((ValueError, TypeError)):
            vision.normalize({"ocr": [], **context}, "service", "id", [])


def test_scene_model_missing_or_modified_is_not_used(tmp_path):
    from apps.vision.scene import artifacts, classify

    assert classify(Image.new("RGB", (4, 4)), tmp_path)["status"] == "model_not_installed"
    (tmp_path / "encoder.onnx").write_bytes(b"not a model")
    (tmp_path / "scene.lock.json").write_text(
        json.dumps(
            {
                "encoder": {"file": "encoder.onnx", "sha256": "wrong"},
                "text": {"file": "scene-text.json", "sha256": "wrong"},
            }
        )
    )
    assert artifacts(tmp_path) is None
