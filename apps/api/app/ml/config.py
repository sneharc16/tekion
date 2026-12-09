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

SCAN_VERSION = "scan-log-v1"
SCAN = {
    "stable_window_max": 10,
    "stable_window_min": 3,
    "stable_spread_pp": 0.5,
    "rest_current_a": 2.0,
    "cell_spread_v": 0.05,
    "temperature_spread_c": 5.0,
    "energy_min_soc_change_pp": 30.0,
}
