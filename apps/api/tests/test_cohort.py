import copy
import json
from datetime import date
import pytest
from fastapi.testclient import TestClient
from apps.api.app.ml.cohort import interpolate, cohort_context, load_artifact
from apps.api.app.ml.cohort_map import proxy_for
from apps.api.app.main import app
from apps.api.app.domain import assess, appraisal


def fixture_artifact():
    # Explicit synthetic test table, never used by the runtime loader or shipped as model output.
    return {
        "version": "test-fixture-only",
        "rows": {
            "nmc622:chicago:12000": {
                "p10": [1 - m * 0.003 for m in range(181)],
                "p50": [1 - m * 0.002 for m in range(181)],
                "p90": [1 - m * 0.001 for m in range(181)],
            }
        },
        "assumptions": ["Synthetic unit-test fixture"],
    }


def test_interpolation_bounds_and_monotonicity():
    values = [1 - i * 0.002 for i in range(181)]
    results = [interpolate(values, i / 2) for i in range(361)]
    assert all(0 <= b <= a <= 1 for a, b in zip(results, results[1:]))
    assert interpolate(values, 0.5) == pytest.approx(0.999)
    with pytest.raises(ValueError):
        interpolate(values, 181)
    with pytest.raises(ValueError):
        interpolate([float("nan")] * 181, 1)
    with pytest.raises(ValueError):
        interpolate([0.9, 1] + [0.8] * 179, 1)


def test_unknown_age_replacement_age_and_unverified_chemistry():
    assessment = assess([], "replacement", date(2026, 11, 16))
    v = {
        "pack": "replacement",
        "in_service": "2020-01-01",
        "make": "Unknown",
        "model": "Unknown",
        "year": 2025,
    }
    assert cohort_context(v, {}, assessment, artifact=fixture_artifact())["status"] == "unknown_age"
    assert proxy_for(v)["basis"] == "unverified proxy"
    result = cohort_context(
        v, {"start_date": "2025-11-16"}, assessment, artifact=fixture_artifact()
    )
    assert result["pack_age_months"] == 12
    assert result["annual_miles_band"] == 12000
    assert result["climate"] == "chicago"
    assert any("Typical mileage assumed" in a for a in result["assumptions"])
    assert result["interval"] == [96, 99]


@pytest.mark.parametrize(
    "value,phrase", [(50, "Below modeled"), (95, "Consistent with"), (100, "Above modeled")]
)
def test_expectation_is_context_only(value, phrase):
    # Source allowance included; high branch is tested as a rule, not an eligible reading.
    v = {"pack": "original", "in_service": "2023-11-17"}
    h = {
        "as_of": "2026-11-16",
        "input_ids": ["r"],
        "last": {"value": value, "source": "Independent test"},
    }
    result = cohort_context(v, {}, h, artifact=fixture_artifact())
    assert phrase in result["expectation"]
    assert "cohort" not in h


def test_cold_start_context_never_becomes_health_pricing_or_public_data(monkeypatch):
    v = {"pack": "original", "in_service": "2024-11-16"}
    h = assess([], "original", date(2026, 11, 16))
    before = copy.deepcopy(h)
    result = cohort_context(v, {}, h, artifact=fixture_artifact())
    assert result["cold_start"] and result["status"] == "context"
    assert h == before and h["interval"] is None
    assert appraisal(h, 20000, "no")["interval"] is None
    c = TestClient(app)
    c.post("/api/session", json={"role": "manager"})
    vehicle = c.get("/api/vehicles/2").json()
    assert "cohort" in vehicle
    assert "cohort" not in json.dumps(c.post("/api/vehicles/2/reports", json={}).json()["payload"])
    monkeypatch.setenv("COHORT_COLD_START_CONTEXT", "false")
    # Use a known no-history additive example for the visibility gate.
    assert "cohort" not in c.get("/api/vehicles/vision-27").json()
    c.post("/api/session", json={"role": "technician"})
    assert "cohort" in c.get("/api/vehicles/1").json()
    c.post("/api/session", json={"role": "sales"})
    assert "cohort" not in c.get("/api/vehicles/1").json()


def test_real_artifact_if_present_is_bounded_complete_and_small():
    data, sha = load_artifact()
    if data is None:
        pytest.skip("Cohort artifact not generated; unit fixtures cover safe unavailable behavior")
    assert sha and data["blast_version"] == "1.1.3"
    assert len(data["rows"]) == 48
    for row in data["rows"].values():
        for month in range(181):
            values = [interpolate(row[key], month) for key in ("p10", "p50", "p90")]
            assert 0 <= values[0] <= values[1] <= values[2] <= 1
