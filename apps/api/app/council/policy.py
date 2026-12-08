"""Separate Council policy, not the deterministic appraisal POLICY."""

from types import MappingProxyType
import math

DEFAULT = MappingProxyType(
    {
        "version": "council-policy-v1",
        "revision": 1,
        "independent_test_cost": 150.0,
        "underpay_weight": 0.5,
    }
)
LABEL = "Demo assumption; not a quoted test price or market calibration"


def policy_values(policy=None):
    result = dict(DEFAULT)
    for key in ("independent_test_cost", "underpay_weight", "revision"):
        value = (policy or {}).get(key, result[key])
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError("Invalid Council policy value")
        if (
            not 0
            <= value
            <= {"independent_test_cost": 10000, "underpay_weight": 10, "revision": 1000000}[key]
        ):
            raise ValueError("Council policy value out of bounds")
        result[key] = value
    return result
