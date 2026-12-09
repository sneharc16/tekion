"""Deterministic Gaussian quadrature for an advisory, assumption-dependent test decision.

The option to ignore a test is retained. A test cannot have negative information
value before its separately displayed cost. Numerical clipping is disclosed.
"""

import math
from dataclasses import replace
from .hypothetical import hypothetical_offer, derived_fact

VERSION = "council-voi-v1"
GRID = 41


def normal_grid(mean, variance):
    if variance <= 1e-12:
        return [(mean, 1.0)]
    sd = math.sqrt(variance)
    points = [
        (mean + sd * (-4 + i * 8 / (GRID - 1)), math.exp(-0.5 * (-4 + i * 8 / (GRID - 1)) ** 2))
        for i in range(GRID)
    ]
    total = sum(weight for _, weight in points)
    return [(value, weight / total) for value, weight in points]


def belief(case):
    mean, variance = case.find("shadow_raw_mean"), case.find("shadow_variance")
    if mean is not None and variance is not None and variance >= 0:
        return mean, variance, "kalman-v2-shadow"
    interval = case.find("cohort_interval")
    if interval:
        lo, hi = interval
        return (
            (lo + hi) / 2,
            ((hi - lo) / (2 * 1.2815515655446004)) ** 2,
            "cohort context approximation",
        )
    return None


def battery_value(case, health):
    delta = (max(0, min(100, health)) - case.find("reference_health")) * case.find(
        "dollars_per_point"
    )
    return case.find("base_value") + max(-case.find("cap"), min(case.find("cap"), delta))


def loss(offer, value, underpay_weight):
    return max(0, offer - value) + underpay_weight * max(0, value - offer)


def expected_loss(case, offer, mean, variance):
    return sum(
        weight * loss(offer, battery_value(case, health), case.find("council_underpay_weight"))
        for health, weight in normal_grid(mean, variance)
    )


def offer_options(interval, base):
    if interval is None:
        return {"hold_battery_claim": base}
    return {
        "offer_low": interval[0],
        "offer_mid": round(sum(interval) / 2),
        "offer_high": interval[1],
    }


def compute_voi(case, sigma_test=0.75):
    if not math.isfinite(sigma_test) or sigma_test <= 0:
        raise ValueError("Test noise must be positive and finite")
    base = {
        "version": VERSION,
        "status": "not_computable",
        "test_cost": case.find("council_independent_test_cost"),
        "assumptions": [
            "Demo loss weights and test cost, not market calibration.",
            "Normal belief, fixed 41-point quadrature over four standard deviations.",
            "Hypothetical independent test has a comparable measurement method and reference.",
            "Same-day test is correlated under interval-v1; existing engine gates remain.",
            "The option to retain the current offer is included; test cost is separate.",
        ],
    }
    if case.find("forecast_pricing"):
        return {
            **base,
            "reason": "The test-cost model assumes flat pricing; this offer uses forecast pricing.",
        }
    distribution = belief(case)
    if case.find("battery_included") == "unknown" or distribution is None:
        return {
            **base,
            "reason": "Resolve valuation basis and obtain an available belief before this comparison.",
        }
    mean, variance, source = distribution
    options = offer_options(case.find("offer_interval"), case.find("base_value"))
    losses = {
        action: expected_loss(case, amount, mean, variance) for action, amount in options.items()
    }
    best = min(losses, key=lambda a: (losses[a], a))
    baseline = losses[best]
    base.update(
        status="computed", belief_source=source, expected_losses=losses, test_noise_pp=sigma_test
    )
    if case.find("battery_included") == "yes" or variance <= 1e-12:
        return {
            **base,
            "evsi": 0.0,
            "expected_loss_now": baseline,
            "expected_loss_after": baseline,
            "p_decision_changes": 0.0,
            "numerical_correction": 0.0,
            "reason": "Offers do not move or the belief has no remaining variance.",
        }
    noise = sigma_test**2
    posterior_variance = variance * noise / (variance + noise)
    after, changes = 0.0, 0.0
    for z, probability in normal_grid(mean, variance + noise):
        posterior_mean = mean + variance / (variance + noise) * (z - mean)
        offer = hypothetical_offer(case, z)
        possible = offer_options(offer["interval"], case.find("base_value"))
        possible["retain_current"] = options[best]
        action = min(
            possible,
            key=lambda a: (expected_loss(case, possible[a], posterior_mean, posterior_variance), a),
        )
        after += probability * expected_loss(
            case, possible[action], posterior_mean, posterior_variance
        )
        if abs(possible[action] - options[best]) >= 1:
            changes += probability
    raw = baseline - after
    # Grid integration/rounding can give a tiny negative quantity; expose correction.
    return {
        **base,
        "evsi": round(max(0, raw), 2),
        "expected_loss_now": round(baseline, 2),
        "expected_loss_after": round(min(baseline, after), 2),
        "p_decision_changes": round(changes, 4),
        "numerical_correction": round(max(0, -raw), 6),
    }


def with_voi(case, result):
    if result["status"] != "computed":
        return case
    derived = tuple(
        derived_fact(case, name, result[name], "USD" if name != "p_decision_changes" else None)
        for name in ("evsi", "expected_loss_now", "expected_loss_after", "p_decision_changes")
    )
    losses = tuple(
        derived_fact(case, "expected_loss_" + action, value, "USD")
        for action, value in result["expected_losses"].items()
    )
    return replace(case, facts=case.facts + derived + losses)
