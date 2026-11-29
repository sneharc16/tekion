import io
import json
import time
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from apps.api.app.main import app, _sign_session
from apps.api.app.store import engine, all_records
from apps.api.app.ml.scan_logs import parse
from apps.api.app.domain import ALLOWANCE
from apps.api.tests.test_integrity import vehicle_pair

SAMPLE = Path("data/seed/logs/health-session.csv").read_bytes()


def test_scan_presets_stable_window_energy_and_advisory_thresholds():
    r = parse(SAMPLE)
    assert r["candidate"]["value"] == 92.05
    assert r["candidate"]["stable_rows"] == 10
    assert r["candidate"]["odometer"] == 60000
    assert r["candidate"]["date"] == "2026-11-16"
    assert r["energy"]["usable_kwh"] == 60
    assert "health" not in r["energy"]
    assert len(r["flags"]) == 3
    assert "Third-party scan tool log" not in ALLOWANCE


@pytest.mark.parametrize(
    "name",
    [
        "soc",
        "SOC (%)",
        "State of charge",
        "state_of_charge",
        "StateOfCharge",
        "charge_level",
        "SOC_pct",
        "battery level",
    ],
)
def test_charge_columns_cannot_supply_health(name):
    content = (name + "\n80\n80\n80\n").encode()
    with pytest.raises(ValueError, match="cannot be mapped"):
        parse(content, {"soh": name})
    result = parse(content, {"soc": name})
    assert not result["candidate"].get("value")


def test_scan_mapping_units_unknown_and_bad_values():
    assert parse(b"Unknown\n10\n")["status"] == "mapping_required"
    r = parse(
        b"Health,ODO,Date\n92,10000,2026-11-16\n92,10001,2026-11-16\n92,10002,2026-11-16",
        {"soh": "Health", "odometer": "ODO", "timestamp": "Date"},
    )
    assert r["candidate"]["value"] == 92
    assert "date" not in r["candidate"] and "odometer" not in r["candidate"]
    assert any("timezone" in f for f in r["flags"])
    r = parse(b"SOH\n92\n101\n92", {"soh": "SOH"})
    assert "value" not in r["candidate"]
    r = parse(b"SOH\n92\n=SUM(1)\n92", {"soh": "SOH"})
    assert "value" not in r["candidate"]
    for content in [
        b"",
        b"\x00SOH\n92",
        b"SOH,SOH\n92,92",
        b"SOH\n92,1",
        b"SOH\n" + b"92\n" * 200001,
    ]:
        with pytest.raises(ValueError):
            parse(content)
    with pytest.raises(ValueError, match="5 MB"):
        parse(b"x" * (5 * 1024 * 1024 + 1))


def test_charge_energy_without_health_and_counter_reset():
    data = Path("data/seed/logs/charge-only.csv").read_bytes()
    mapping = {"timestamp": "timestamp", "soc": "soc_pct", "charge_kwh": "charge_kwh"}
    r = parse(data, mapping)
    assert "value" not in r["candidate"] and r["energy"]["usable_kwh"] == 60
    assert parse(data.replace(b"80,37", b"80,2"), mapping)["energy"] is None


def test_scan_api_proposes_only_tenant_scope_retry_confirm_and_privacy():
    c = TestClient(app)
    c.post("/api/session", json={"role": "technician"})
    first, second = vehicle_pair()
    with Session(engine) as s:
        before = len(all_records(s, "reading"))
        drafts = len(all_records(s, "draft"))
    url = f"/api/vehicles/{first}/scan-logs"
    result = c.post(url, files={"file": ("log.csv", SAMPLE, "text/csv")})
    assert result.status_code == 200, result.text
    run = result.json()
    assert "original_csv" not in run
    assert c.post(url, files={"file": ("log.csv", SAMPLE, "text/csv")}).json()["id"] == run["id"]
    with Session(engine) as s:
        assert len(all_records(s, "reading")) == before and len(all_records(s, "draft")) == drafts
        assert any(r["original_csv"] == SAMPLE.decode() for r in all_records(s, "scan_log"))
    body = {
        "value": 92.05,
        "measurement": "health",
        "date": "2026-11-16",
        "odometer": 60000,
        "unit": "mi",
        "source": "Third-party scan tool log",
        "pack": "original",
        "scan_log": run["id"],
    }
    assert c.post(f"/api/service-visits/{second}/capture-drafts", json=body).status_code == 404
    draft = c.post(f"/api/service-visits/{first}/capture-drafts", json=body).json()
    saved = c.post("/api/capture-drafts/" + draft["id"] + "/confirm")
    assert saved.status_code == 200, saved.text
    assert saved.json()["reading"]["scan_provenance"]["run_id"] == run["id"]
    assert (
        c.post("/api/capture-drafts/" + draft["id"] + "/confirm").json()["status"]
        == "already confirmed"
    )
    body.update(date="2026-11-15", value=91)
    another = c.post(f"/api/service-visits/{first}/capture-drafts", json=body).json()
    assert (
        c.post("/api/capture-drafts/" + another["id"] + "/confirm").json()["detail"]["code"]
        == "duplicate"
    )
    c.post("/api/session", json={"role": "sales"})
    assert c.post(url, files={"file": ("log.csv", SAMPLE, "text/csv")}).status_code == 403
    assert c.get(url + "/" + run["id"]).status_code == 403
    assert "scan_provenance" not in c.get("/api/vehicles/" + first).text
    other = TestClient(app)
    other.cookies.set(
        "bt_session",
        _sign_session({"role": "manager", "dealer": "other", "expires_at": time.time() + 100}),
    )
    assert other.get(url + "/" + run["id"]).status_code == 404
    c.post("/api/session", json={"role": "manager"})
    report = c.post(f"/api/vehicles/{first}/reports", json={}).json()["payload"]
    assert "scan_provenance" not in json.dumps(report) and "original_csv" not in json.dumps(report)


def test_api_csv_limits_and_invalid_mapping():
    c = TestClient(app)
    c.post("/api/session", json={"role": "manager"})
    url = "/api/vehicles/1/scan-logs"
    assert c.post(url, files={"file": ("bad.exe", SAMPLE)}).status_code == 422
    assert (
        c.post(
            url, files={"file": ("bad.csv", io.BytesIO(b"x" * (5 * 1024 * 1024 + 1)))}
        ).status_code
        == 413
    )
    assert (
        c.post(url, files={"file": ("log.csv", SAMPLE)}, data={"mapping": "not json"}).status_code
        == 422
    )
