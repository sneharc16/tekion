"""Small static cohort lookup. No network, learned VIN estimate or pricing input."""

import hashlib
import json
import math
from datetime import date
from pathlib import Path
from functools import lru_cache
from ..domain import ALLOWANCE
from .cohort_map import proxy_for

ARTIFACT = Path(__file__).parent / "artifacts/cohort_v1.json"
FLEET = {
    "label": "Published fleet aggregate, not this vehicle",
    "source_url": "https://www.geotab.com/uk/press-release/ev-battery-health-degradation-fast-charging-study/",
    "source_date": "2026-01-13",
    "reviewed_date": "2026-11-29",
    "summary": "Geotab reported 2.3% average annual degradation across more than 22,700 EVs and 21 makes/models. Mostly AC/lower-power charging averaged about 1.5%, versus up to 3.0% with heavy DC charging above 100 kW; hot climates averaged about 0.4 percentage points faster annual degradation.",
    "limitations": "Aggregate telematics research, not a vehicle-level training dataset or calibrated distribution for this VIN. Charging and lifetime climate are unknown here.",
}


@lru_cache(maxsize=1)
def load_artifact():
    if not ARTIFACT.is_file():
        return None, None
    try:
        content = ARTIFACT.read_bytes()
        if len(content) > 300000:
            return None, None
        data = json.loads(content)
    except (OSError, ValueError):
        return None, None
    if not isinstance(data, dict):
        return None, None
    if data.get("version") != "cohort-v1" or data.get("status") != "simulated":
        return None, None
    return data, hashlib.sha256(content).hexdigest()


def interpolate(values, month):
    if len(values) != 181 or not 0 <= month <= 180:
        raise ValueError("Age outside modeled horizon")
    if any(
        not isinstance(v, (int, float)) or not math.isfinite(v) or not 0 <= v <= 1 for v in values
    ):
        raise ValueError("Invalid model capacity")
    if any(b > a + 1e-8 for a, b in zip(values, values[1:])):
        raise ValueError("Model envelope is not monotone")
    left = int(month)
    right = min(180, left + 1)
    return values[left] + (month - left) * (values[right] - values[left])


def cohort_context(vehicle, pack, assessment, dealer=None, artifact=None):
    proxy = proxy_for(vehicle)
    base = {
        "status": "unavailable",
        "method": "cohort-v1",
        "proxy": proxy,
        "fleet_reference": FLEET,
        "cold_start": not assessment.get("input_ids"),
        "reason": "Modeled range unavailable; no simulated artifact installed",
    }
    start = pack.get("start_date") or (
        vehicle.get("in_service") if vehicle.get("pack") == "original" else None
    )
    try:
        age = (date.fromisoformat(assessment["as_of"]) - date.fromisoformat(start)).days / (
            365 / 12
        )
    except (TypeError, ValueError, KeyError):
        return dict(base, status="unknown_age", reason="Pack age unknown; no modeled range")
    if not 0 <= age <= 180:
        return dict(
            base, status="outside_horizon", reason="Pack age outside the 0–15 year modeled horizon"
        )
    if artifact is None:
        artifact, sha = load_artifact()
    else:
        sha = hashlib.sha256(json.dumps(artifact, sort_keys=True).encode()).hexdigest()
    if not artifact:
        return base
    climate = (dealer or {}).get("climate", "chicago")
    if climate not in ("mild", "hot", "cold", "chicago"):
        climate = "chicago"
    annual = assessment.get("annual_miles")
    assumed_mileage = (
        not isinstance(annual, (int, float)) or not math.isfinite(annual) or annual <= 0
    )
    band = 12000 if assumed_mileage else min((8000, 12000, 20000), key=lambda v: abs(v - annual))
    row = artifact.get("rows", {}).get(f"{proxy['key']}:{climate}:{band}")
    if not row:
        return dict(base, reason="No compatible modeled scenario available")
    try:
        lo, mid, hi = [interpolate(row[key], age) * 100 for key in ("p10", "p50", "p90")]
        if not lo <= mid <= hi:
            raise ValueError("Reversed model interval")
    except (TypeError, ValueError, KeyError):
        return dict(base, reason="Modeled scenario failed validation")
    last = assessment.get("last")
    expectation = None
    if last:
        allowance = ALLOWANCE.get(last["source"], 4)
        expectation = (
            "Below modeled range. Consider an independent test before pricing."
            if last["value"] < lo - allowance
            else "Above modeled range. Verify the measurement method or a recent BMS recalibration."
            if last["value"] > hi + allowance
            else "Consistent with modeled range for age and assumed climate"
        )
    assumptions = list(artifact.get("assumptions", [])) + [
        "Typical mileage assumed (12,000 mi/year)"
        if assumed_mileage
        else f"Nearest modeled mileage band: {band:,} mi/year",
        f"Illustrative {climate} ambient-temperature scenario; vehicle lifetime climate and pack thermal management are unknown",
        "Chemistry is an unverified proxy, not the identity of the installed pack",
    ]
    return dict(
        base,
        status="context",
        reason="Modeled scenario context only, not this vehicle's health estimate",
        interval=[math.floor(lo), math.ceil(hi)],
        median=round(mid, 1),
        pack_age_months=round(age, 1),
        annual_miles_band=band,
        climate=climate,
        assumptions=assumptions,
        expectation=expectation,
        artifact_sha256=sha,
    )
