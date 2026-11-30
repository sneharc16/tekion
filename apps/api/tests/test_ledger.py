import json
import time
from pathlib import Path
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from apps.api.app.main import app, _sign_session
from apps.api.app.ml.registry import model_ledger
from apps.api.app.ml.assist import proposal, confirmed, summary
from apps.api.app.store import engine, get, put
from apps.api.tests.test_integrity import vehicle_pair, picture, encoded, upload
from apps.api.app.contracts import PublicReading


def test_ledger_fixture_zero_network_saved_metrics_and_role_access(monkeypatch):
    monkeypatch.setenv("DATA_MODE", "fixture")
    monkeypatch.setenv("VISION_PROVIDER", "service")
    monkeypatch.setenv("VISION_SERVICE_URL", "https://team.test")
    monkeypatch.setenv("VISION_SERVICE_SECRET", "x" * 32)

    def forbidden(request):
        raise AssertionError("Fixture mode contacted a service")

    with httpx.Client(transport=httpx.MockTransport(forbidden)) as client:
        data = model_ledger(client)
    assert len(data["models"]) == 11
    models = {m["id"]: m for m in data["models"]}
    assert models["ocr-provider"]["status"] == "not_installed"
    assert models["scene"]["evaluation"]["label"] == "Not yet evaluated"
    assert any("0 / 100" in metric for metric in models["field-rules"]["evaluation"]["metrics"])
    c = TestClient(app)
    for role, code in [("manager", 200), ("technician", 200), ("sales", 403)]:
        c.post("/api/session", json={"role": role})
        assert c.get("/api/models").status_code == code
        assert c.get("/api/assist-summary").status_code == (200 if role == "manager" else 403)


def test_service_health_merges_only_reviewed_model_information(monkeypatch):
    monkeypatch.setenv("DATA_MODE", "live")
    monkeypatch.setenv("VISION_PROVIDER", "service")
    monkeypatch.setenv("VISION_SERVICE_URL", "https://team.test")
    monkeypatch.setenv("VISION_SERVICE_SECRET", "x" * 32)

    def reply(request):
        return httpx.Response(
            200,
            json={
                "tasks": {"ocr": "active", "scene": "experimental"},
                "models": [
                    {"id": "rapidocr", "version": "3.4.2", "secret": "DO_NOT_LEAK"},
                    {"id": "scene", "version": "test-version", "artifact_sha256": "a" * 64},
                ],
            },
        )

    with httpx.Client(transport=httpx.MockTransport(reply)) as client:
        data = model_ledger(client)
    assert "DO_NOT_LEAK" not in json.dumps(data)
    assert next(m for m in data["models"] if m["id"] == "scene")["status"] == "experimental"
    with httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(503))) as client:
        assert (
            next(m for m in model_ledger(client)["models"] if m["id"] == "ocr-provider")["status"]
            == "not_installed"
        )


def test_assist_counts_are_record_based_not_accuracy():
    a = confirmed(
        proposal(
            "r",
            "test",
            {"value": 92, "unit": "mi", "date": "2026-11-16"},
            [{"rule_version": "test"}],
        ),
        {"value": 91, "unit": "mi", "date": "2026-11-16"},
    )
    record = {"id": "reading", "assist": a, "integrity": {"flags": [{"code": "review"}]}}
    counts = summary(
        [
            {
                "candidate": {"odometer": 12000, "unit": "mi"},
                "fields": [{"name": "charge"}, {"name": "odometer"}],
            }
        ],
        [],
        [record],
        [record],
    )
    assert counts["proposals_made"] == 2
    assert counts["fields_edited"] == 1 and counts["fields_accepted_unchanged"] == 2
    assert counts["accepted_unchanged_percent"] == 66.7
    assert counts["soc_traps_caught"] == 1 and counts["integrity_flags_raised"] == 1
    assert summary([], [], [], [])["accepted_unchanged_percent"] is None


def test_frozen_vision_proposal_acceptance_and_buyer_capture_allowlist():
    c = TestClient(app)
    c.post("/api/session", json={"role": "manager"})
    first, _ = vehicle_pair()
    key = upload(c, encoded(picture(7301)))
    with Session(engine) as s:
        source = get(s, "attachment", key)
        source["latest_analysis"] = "ledger-vision-test"
        put(s, "attachment", key, source)
        run = {
            "id": "ledger-vision-test",
            "attachment": key,
            "provider": "synthetic-test",
            "candidate": {
                "value": 92,
                "measurement": "health",
                "odometer": 12000,
                "unit": "mi",
                "date": "2026-11-16",
            },
            "provenance": {"rule_version": "unit-test"},
            "fields": [],
        }
        put(s, "vision_run", run["id"], run)
        s.commit()
    body = {
        "value": 91,
        "measurement": "health",
        "date": "2026-11-16",
        "odometer": 12000,
        "unit": "mi",
        "source": "OEM diagnostic tool",
        "pack": "original",
        "attachment": key,
        "vision_run": run["id"],
    }
    d = c.post(f"/api/service-visits/{first}/capture-drafts", json=body).json()
    with Session(engine) as s:
        run["candidate"]["value"] = 99
        put(s, "vision_run", run["id"], run)
        s.commit()
    saved = c.post("/api/capture-drafts/" + d["id"] + "/confirm").json()["reading"]
    assert saved["assist"]["proposed_fields"]["value"] == 92
    assert saved["assist"]["accepted_unchanged"]["value"] is False
    assert saved["assist"]["accepted_unchanged"]["odometer"] is True
    report = c.post(f"/api/vehicles/{first}/reports", json={}).json()
    assert report["payload"]["readings"][0]["capture"] == "Photo, reviewed by staff"
    assert set(report["payload"]["readings"][0]) == {"date", "value", "source", "miles", "capture"}
    assert not any(
        k in json.dumps(report["payload"])
        for k in ["assist", "synthetic-test", "proposed_fields", "integrity_flags"]
    )
    c.post("/api/session", json={"role": "sales"})
    assert '"assist"' not in c.get("/api/vehicles/" + first).text
    other = TestClient(app)
    other.cookies.set(
        "bt_session",
        _sign_session({"role": "manager", "dealer": "other", "expires_at": time.time() + 100}),
    )
    assert other.get("/api/assist-summary").json()["proposals_made"] == 0


def test_public_capture_enum_and_saved_eval_summary_match():
    assert PublicReading(date="2026-11-16", value=92, source="legacy", miles=10000).capture is None
    with pytest.raises(ValueError):
        PublicReading(date="2026-11-16", value=92, source="bad", miles=10000, capture="model-name")
    source = json.loads(Path("docs/ml/vision-eval.json").read_text())
    saved = json.loads(Path("apps/api/app/ml/artifacts/ledger_evaluations.json").read_text())
    assert str(source["soc_trap"]["cases"]) in saved["field-rules"]["metrics"][1]
