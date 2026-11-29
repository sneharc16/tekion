"""Versioned illustrative shadow assumptions, not learned calibration."""

KALMAN_VERSION = "kalman-config-v1"
KALMAN = {
    "initial_health": 100.0,
    "initial_health_sd": 3.0,
    "initial_rate": -2.0,
    "initial_rate_sd": 2.0,
    "unknown_age_variance": 25.0,
    "q_r": 0.25,
    "q_h": 0.05,
    "innovation_limit": 3.0,
    "source_allowance_divisor": 2.0,
}
