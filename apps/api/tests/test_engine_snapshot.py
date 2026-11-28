"""The pre-ML snapshot is immutable. Diagnose changes; never regenerate to pass."""

import json
from datetime import date
from pathlib import Path
import pytest
from apps.api.app.domain import assess, appraisal, remaining_life

SNAPSHOT = json.loads((Path(__file__).parent / "golden/engine_v1.json").read_text())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


@pytest.mark.parametrize("case", SNAPSHOT["cases"], ids=lambda c: c["vehicle"]["stock"])
def test_engine_v1_golden(case):
    v, policy = case["vehicle"], case["policy"]
    h = assess(case["readings"], v["pack"], date.fromisoformat(case["today"]))
    actual = {
        "assessment": h,
        "life": remaining_life(h),
        "manager_life": remaining_life(h, policy["reference_health"]),
        "appraisal": {
            included: appraisal(h, v["base"], included, policy)
            for included in ("yes", "no", "unknown")
        },
    }
    assert canonical(actual) == canonical(case["expected"])
