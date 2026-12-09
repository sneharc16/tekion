"""Protect the seller against discounts unsupported by actual vehicle evidence."""

from .base import latest, support


def propose(case):
    agent = "seller_advocate"
    reading = latest(case)
    if not reading:
        return [support(agent, case, "S6", "hold_battery_claim", "no_eligible_readings")]
    action = "offer_high" if reading.value >= case.find("reference_health") else "offer_mid"
    arguments = [support(agent, case, "S1", action, "health", subject=reading.subject_id)]
    if case.find("health_slope") is not None:
        arguments.append(support(agent, case, "S2", "offer_mid", "health", "health_slope"))
    if case.find("warranty_verified"):
        arguments.append(
            support(
                agent,
                case,
                "S5",
                "offer_mid",
                "health",
                "warranty_verified",
                "warranty_days",
                "warranty_miles",
            )
        )
    if case.find("no_recent_readings"):
        arguments.append(
            support(agent, case, "S6", "test_before_final_offer", "no_recent_readings")
        )
    return arguments
