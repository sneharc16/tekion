import json
from datetime import date, timedelta
from fastapi.testclient import TestClient
from apps.api.app.domain import assess, appraisal, eligible_points
from apps.api.app.ml.kalman import estimate
from apps.api.app.main import app

TODAY = date(2026, 11, 16)


def readings(n=7, slope=-2):
    return [
        {
            "id": str(i),
            "pack": "original",
            "state": "confirmed",
            "measurement": "health",
            "basis": "usable capacity",
            "source": "Independent test",
            "value": 100 + slope * i,
            "date": str(TODAY - timedelta(days=365 * (n - i - 1))),
            "miles": 10000 * i,
        }
        for i in range(n)
    ]


def test_zero_and_single_reading_prior_boundaries():
    empty = estimate([], "original", TODAY)
    assert empty["status"] == "insufficient_evidence"
    assert "mean_today" not in empty and "interval95" not in empty
    one = readings(1)
    one[0]["value"] = 87
    result = estimate(one, "original", TODAY)
    assert result["rate_basis"] == "prior only"
    assert result["mean_today"] == 87
    assert result["interval95"][0] < 87 < result["interval95"][1]


def test_noiseless_linear_rate_and_determinism():
    rows = readings(9, -2.5)
    h = assess(rows, "original", TODAY)
    result = estimate(rows, "original", TODAY, h)
    assert abs(result["rate_mean"] + 2.5) < 0.2
    assert abs(result["mean_today"] - rows[-1]["value"]) < 0.2
    assert result["agreement"] == "agree"
    assert result == estimate(rows, "original", TODAY, h)
    json.dumps(result, allow_nan=False)


def test_outlier_flag_robust_update_does_not_exclude_reading():
    rows = readings(7)
    baseline = estimate(rows, "original", TODAY)
    rows[-1]["value"] = 40
    result = estimate(rows, "original", TODAY)
    assert result["innovations"][-1]["flagged"]
    assert abs(result["mean_today"] - baseline["mean_today"]) < 3
    assert rows[-1]["id"] in result["input_ids"]
    assert result["independent_dates"] == len(rows)


def test_pack_method_and_same_day_independence():
    rows = readings(4)
    other_pack = [dict(r, id="other-" + r["id"], pack="old", value=40) for r in rows]
    result = estimate(rows, "original", TODAY)
    assert estimate(rows + other_pack, "original", TODAY) == result
    duplicates = [dict(rows[-1], id="copy", source="Independent test")]
    repeated = estimate(rows + duplicates, "original", TODAY)
    assert repeated["independent_dates"] == result["independent_dates"]
    assert repeated["interval95"] == result["interval95"]
    conservative = estimate(
        rows + [dict(rows[-1], id="manual", source="Manual transcription")], "original", TODAY
    )
    assert (
        conservative["interval95"][1] - conservative["interval95"][0]
        >= result["interval95"][1] - result["interval95"][0]
    )
    changed = dict(rows[-1], id="new-method", method="Measured usable energy", created_at="z")
    eligible = eligible_points(rows + [changed], "original", TODAY)
    assert eligible["points"] == [changed]
    assert estimate(rows + [changed], "original", TODAY)["independent_dates"] == 1


def test_known_start_clamping_and_probability():
    rows = readings(1)
    rows[0]["value"] = 0
    result = estimate(rows, "original", TODAY, start_date="2020-01-01")
    assert result["start_basis"] == "documented pack start"
    assert 0 <= result["interval95"][0] <= result["interval95"][1] <= 100
    assert 0 <= result["p_below_80_in_24m"] <= 1
    assert result["raw"]["covariance"][0] > 0


def test_shadow_role_boundaries_decision_snapshot_and_public_exclusion(monkeypatch):
    from sqlalchemy.orm import Session
    from apps.api.app.store import engine, get, put, all_records

    key = "shadow-test-vehicle"
    with Session(engine) as session:
        source = get(session, "vehicle", "5")
        put(session, "vehicle", key, dict(source, id=key, decision_revision=0))
        for row in all_records(session, "reading"):
            if row["vehicle"] == "5":
                rid = "shadow-test-" + row["id"]
                put(session, "reading", rid, dict(row, id=rid, vehicle=key))
        session.commit()
    c = TestClient(app)
    c.post("/api/session", json={"role": "manager"})
    vehicle = c.get("/api/vehicles/shadow-test-vehicle").json()
    assert "shadow" in vehicle and vehicle["shadow"]["provenance"]["input_id"]
    assert vehicle["recommendation"] == appraisal(
        vehicle["assessment"],
        vehicle["base"],
        vehicle["included"],
        vehicle["policy"],
        vehicle["recommendation"]["pricing"],
    )
    offers = [
        f["value"]
        for f in vehicle["council_review"]["case_file"]["facts"]
        if f["name"] == "offer_interval"
    ]
    assert offers == [vehicle["recommendation"]["interval"]]
    decision = c.post(
        "/api/vehicles/shadow-test-vehicle/appraisals",
        json={
            "revision": vehicle["revision"],
            "base": vehicle["base"],
            "included": vehicle["included"],
            "reason": "Reviewing synthetic evidence for shadow isolation testing.",
            "operation_id": "shadow-snapshot-test",
            "decision_revision": vehicle.get("decision_revision", 0),
            "policy_version": vehicle["policy"]["version"],
        },
    )
    assert decision.status_code == 200, decision.text
    assert decision.json()["shadow"]["method"] == "kalman-v2-shadow"
    saved_row = next(
        row for row in c.get("/api/vehicles?limit=100").json()["items"] if row["id"] == key
    )
    assert saved_row["last_appraisal"] == {"at": decision.json()["at"], "newer_evidence": False}
    snapshot = c.post("/api/vehicles/shadow-test-vehicle/reports", json={}).json()["payload"]
    assert "shadow" not in json.dumps(snapshot) and "kalman" not in json.dumps(snapshot)
    c.post("/api/session", json={"role": "technician"})
    tech = c.get("/api/vehicles/shadow-test-vehicle").json()
    assert "shadow" in tech and "base" not in tech
    c.post("/api/session", json={"role": "sales"})
    assert "shadow" not in c.get("/api/vehicles/shadow-test-vehicle").json()
    assert c.get("/api/health-model/backtest").status_code == 403
    monkeypatch.setenv("ML_SHADOW_ENABLED", "false")
    c.post("/api/session", json={"role": "manager"})
    assert "shadow" not in c.get("/api/vehicles/shadow-test-vehicle").json()
