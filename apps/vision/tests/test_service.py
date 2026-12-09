import hashlib
import io
import json
import time
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from apps.api.app.ml.signing import signature
from apps.vision.app import app
from apps.vision.pipeline import ready, analyze_bytes

pytestmark = pytest.mark.vision


def test_unsigned_request_rejected(monkeypatch):
    monkeypatch.setenv("VISION_SERVICE_SECRET", "x" * 32)
    c = TestClient(app)
    assert c.post("/v1/analyze", content=b"bad").status_code == 401
    assert c.get("/healthz").json()["provider"] == "team-hosted-vision"


def test_actual_offline_ocr_and_boxed_charge(monkeypatch):
    if not ready():
        pytest.skip("Pinned RapidOCR models/dependencies not installed; run prepare_ocr.py")
    import requests

    monkeypatch.setattr(
        requests, "get", lambda *a, **k: (_ for _ in ()).throw(AssertionError("No runtime network"))
    )
    from pathlib import Path

    for name, expected in [("health", 92), ("charge", None)]:
        result = analyze_bytes(Path("data/seed/sample-" + name + ".png").read_bytes())
        assert result["candidate"]["value"] == expected
        assert result["fields"] and all(f["bbox"] for f in result["fields"])


def test_signed_service_uses_validated_image(monkeypatch):
    monkeypatch.setenv("VISION_SERVICE_SECRET", "x" * 32)
    import apps.vision.app as module

    monkeypatch.setattr(
        module,
        "inprocess",
        lambda path, tasks: {
            "status": "review",
            "sha": hashlib.sha256(path.read_bytes()).hexdigest(),
        },
    )
    c = TestClient(app)
    buf = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(buf, format="PNG")
    request = c.build_request(
        "POST",
        "/v1/analyze",
        files={"image": ("image.png", buf.getvalue(), "image/png")},
        data={"options": json.dumps({"tasks": ["ocr"]})},
    )
    body = request.read()
    stamp = str(int(time.time()))
    request.headers.update(
        {"X-VV-Timestamp": stamp, "X-VV-Signature": signature("x" * 32, stamp, body)}
    )
    assert c.send(request).status_code == 200
