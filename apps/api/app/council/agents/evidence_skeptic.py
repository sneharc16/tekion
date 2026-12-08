"""Challenge source validity and corroboration; no preferred offer or agent loyalty."""

from .base import support, premise_ids
from ..schemes import Argument
from ..verifier import verify


def propose(case):
    if case.find("no_eligible_readings"):
        return [
            support(
                "evidence_skeptic", case, "S6", "test_before_final_offer", "no_eligible_readings"
            )
        ]
    if case.find("health_quality") == "limited" or case.find("warning_codes"):
        return [
            support(
                "evidence_skeptic",
                case,
                "S10",
                "test_before_final_offer",
                "health_quality",
                "warning_codes",
            )
        ]
    interval = case.find("cohort_interval")
    measured = case.find("health_interval")
    if interval and measured and (measured[1] < interval[0] or measured[0] > interval[1]):
        return [
            support(
                "evidence_skeptic",
                case,
                "S4",
                "test_before_final_offer",
                "cohort_interval",
                "health_interval",
            )
        ]
    return []


def examine(case, existing):
    """Select applicable questions, ordered by validity before softer preferences."""
    questions = (
        ("CQ_integrity", ("cross_vehicle_image", "vehicle_mismatch", "vin_mismatch")),
        ("CQ_charge", ("charge_capture_hint",)),
        ("CQ_method", ("measurement_method", "reference_basis")),
        ("CQ_warning", ("warning_codes",)),
        ("CQ_age", ("age_days",)),
        ("CQ_quality", ("health_quality",)),
        ("CQ_single", ("independent_dates",)),
        ("CQ_context", ("chemistry_verified",)),
        ("CQ_shadow", ("rate_prior_only",)),
    )
    out = []
    targets = sorted(
        (a for a in existing if a["verified"] and a["kind"] == "support"),
        key=lambda a: (a["scheme_id"], a["agent"], a["id"]),
    )
    for question, names in questions:
        for target in targets:
            subjects = {case.by_id(i).subject_id for i in target["premises"]}
            ids = premise_ids(case, *names)
            if question in {"CQ_integrity", "CQ_charge", "CQ_method", "CQ_age"}:
                ids = tuple(i for i in ids if case.by_id(i).subject_id in subjects)
            if not ids:
                continue
            argument = Argument(
                "evidence_skeptic", 2, question, ids, target=target["id"], kind="undercut"
            )
            if verify(argument, case, existing)["verified"]:
                out.append(argument)
    return out
