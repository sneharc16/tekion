"""Protect the desk from measured downside, never discount for absent evidence."""

from .base import latest, support


def propose(case):
    agent = "desk_risk"
    reading = latest(case)
    out = []
    if case.find("unresolved_used_integrity"):
        out.append(
            support(agent, case, "S9", "test_before_final_offer", "unresolved_used_integrity")
        )
    if case.find("shadow_agreement") == "disagree":
        out.append(support(agent, case, "S3", "test_before_final_offer", "shadow_agreement"))
    if reading:
        interval = case.find("health_interval")
        if interval and interval[0] < case.find("reference_health"):
            out.append(support(agent, case, "S7", "offer_low", "health", "health_interval"))
        else:
            out.append(
                support(agent, case, "S1", "offer_mid", "health", subject=reading.subject_id)
            )
    return out
