"""Two-state Bayesian shadow, pure Python. Never a decision or pricing method."""

import math
from datetime import date
from ..domain import eligible_points, ALLOWANCE
from .config import KALMAN, KALMAN_VERSION

METHOD = "kalman-v2-shadow"


def predict(x, p, dt):
    dt = max(0.0, dt)
    q_r, q_h = KALMAN["q_r"], KALMAN["q_h"]
    h, r = x
    a, b, c = p  # symmetric [[a,b],[b,c]]
    return [h + dt * r, r], [
        a + 2 * dt * b + dt * dt * c + q_r * dt**3 / 3 + q_h * dt,
        b + dt * c + q_r * dt * dt / 2,
        c + q_r * dt,
    ]


def update(x, p, z, noise):
    a, b, c = p
    residual = z - x[0]
    innovation = residual / math.sqrt(max(a + noise, 1e-12))
    flagged = abs(innovation) > KALMAN["innovation_limit"]
    if flagged:
        noise *= (abs(innovation) / KALMAN["innovation_limit"]) ** 2
    total = max(a + noise, 1e-12)
    k0, k1 = a / total, b / total
    x = [x[0] + k0 * residual, x[1] + k1 * residual]
    # Joseph form (I-KH)P(I-KH)^T + KRK^T, with explicit symmetry.
    u = 1 - k0
    new_a = u * u * a + k0 * k0 * noise
    new_b = u * (b - k1 * a) + k0 * k1 * noise
    new_c = c - 2 * k1 * b + k1 * k1 * a + k1 * k1 * noise
    return x, [max(new_a, 1e-12), new_b, max(new_c, 1e-12)], innovation, flagged


def band(mean, variance, z):
    width = z * math.sqrt(max(0, variance))
    raw = [mean - width, mean + width]
    return [round(max(0, min(100, v)), 2) for v in raw], raw


def estimate(readings, pack, today, decision=None, start_date=None):
    eligible = eligible_points(readings, pack, today)
    points = eligible["points"]
    base = {
        "method": METHOD,
        "config_version": KALMAN_VERSION,
        "status": "insufficient_evidence",
        "as_of": today.isoformat(),
        "input_ids": [r["id"] for r in eligible["usable"]],
        "independent_dates": len(points),
        "exclusions": eligible["exclusions"],
        "limitations": "Shadow only. Credible intervals are conditional on illustrative priors and noise assumptions, not real-world calibrated coverage.",
    }
    if not points:
        return base
    first = date.fromisoformat(points[0]["date"])
    first_noise = (ALLOWANCE.get(points[0]["source"], 4) / KALMAN["source_allowance_divisor"]) ** 2
    try:
        origin = date.fromisoformat(start_date) if start_date else None
    except (ValueError, TypeError):
        origin = None
    known_start = origin is not None and origin < first
    clock = origin if known_start else first
    x = [KALMAN["initial_health"] if known_start else points[0]["value"], KALMAN["initial_rate"]]
    p = [
        KALMAN["initial_health_sd"] ** 2
        if known_start
        else first_noise + KALMAN["unknown_age_variance"],
        0.0,
        KALMAN["initial_rate_sd"] ** 2,
    ]
    innovations = []
    for point in points:
        when = date.fromisoformat(point["date"])
        x, p = predict(x, p, (when - clock).days / 365.25)
        noise = (ALLOWANCE.get(point["source"], 4) / KALMAN["source_allowance_divisor"]) ** 2
        x, p, z, flagged = update(x, p, point["value"], noise)
        innovations.append(
            {
                "id": point["id"],
                "date": point["date"],
                "z": round(z, 4),
                "flagged": flagged,
                "message": "Inconsistent with this pack's history" if flagged else None,
            }
        )
        clock = when
    x, p = predict(x, p, (today - clock).days / 365.25)
    interval80, raw80 = band(x[0], p[0], 1.2815515655446004)
    interval95, raw95 = band(x[0], p[0], 1.959963984540054)
    future, uncertainty = predict(x, p, 2.0)
    probability = 0.5 * (1 + math.erf((80 - future[0]) / math.sqrt(2 * max(uncertainty[0], 1e-12))))
    mean = max(0, min(100, x[0]))
    agreement = "unavailable"
    if decision and decision.get("interval"):
        lo, hi = decision["interval"]
        agreement = (
            "agree"
            if lo <= mean <= hi
            else "partial"
            if interval95[1] >= lo and interval95[0] <= hi
            else "disagree"
        )
    return dict(
        base,
        status="estimated",
        mean_today=round(mean, 2),
        interval80=interval80,
        interval95=interval95,
        raw={"mean": x[0], "interval80": raw80, "interval95": raw95, "covariance": p},
        rate_mean=round(x[1], 3),
        rate_sd=round(math.sqrt(p[2]), 3),
        p_below_80_in_24m=round(max(0, min(1, probability)), 4),
        innovations=innovations,
        agreement=agreement,
        rate_basis="prior only" if len(points) < 2 else "observations and prior",
        start_basis="documented pack start" if known_start else "first eligible measurement",
        config=dict(KALMAN),
    )
