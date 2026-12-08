"""Closed decision menus; values are facts, never agent-generated offers."""

APPRAISAL = (
    "resolve_valuation_basis",
    "offer_high",
    "offer_mid",
    "offer_low",
    "test_before_final_offer",
    "hold_battery_claim",
)
TRIAL = (
    "rely_on_reading",
    "retest_before_relying",
    "propose_exclusion_review",
    "propose_supersession_review",
)
OFFERS = frozenset({"offer_high", "offer_mid", "offer_low"})
TIE_ORDER = (
    "test_before_final_offer",
    "offer_mid",
    "hold_battery_claim",
    "offer_low",
    "offer_high",
    "resolve_valuation_basis",
)
LABELS = {
    "resolve_valuation_basis": "Resolve the starting valuation basis",
    "offer_high": "Consider the upper end of the appraisal range",
    "offer_mid": "Consider the midpoint of the appraisal range",
    "offer_low": "Consider the lower end of the appraisal range",
    "test_before_final_offer": "Obtain an independent test before the final offer",
    "hold_battery_claim": "Hold the battery claim; use the starting valuation",
    "rely_on_reading": "Rely on the reading with its stated limitations",
    "retest_before_relying": "Retest before relying on this reading",
    "propose_exclusion_review": "Review whether to exclude the reading",
    "propose_supersession_review": "Review a correction to the reading",
}


def candidates(case, kind="appraisal"):
    if kind == "reading_trial":
        return set(TRIAL)
    if case.find("battery_included") == "unknown":
        return {"resolve_valuation_basis"}
    allowed = set(APPRAISAL) - {"resolve_valuation_basis"}
    if case.find("offer_interval") is None or case.find("unresolved_used_integrity", False):
        allowed -= OFFERS
    return allowed


def amount(case, action):
    name = {
        "offer_low": "offer_low",
        "offer_mid": "offer_mid",
        "offer_high": "offer_high",
        "test_before_final_offer": "offer_low",
        "hold_battery_claim": "base_offer",
    }.get(action)
    return case.find(name) if name else None
