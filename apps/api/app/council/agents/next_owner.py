"""Ensure the offer is consistent with evidence a buyer report can support."""

from .base import latest, support


def propose(case):
    if not latest(case):
        return [support("next_owner", case, "S6", "hold_battery_claim", "no_eligible_readings")]
    action = "test_before_final_offer" if case.find("health_quality") == "limited" else "offer_mid"
    return [support("next_owner", case, "S10", action, "health_quality", "health")]
