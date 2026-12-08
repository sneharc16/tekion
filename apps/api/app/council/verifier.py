"""The clerk verifies evidence and semantics before arguments reach the judge."""

from .actions import APPRAISAL, OFFERS, TRIAL
from .schemes import CATALOGUE, QUESTIONS, sentence, weight


def result(argument, case, reason=None, guardrail=None):
    return {
        **argument.data(),
        "verified": reason is None,
        "struck_reason": reason,
        "guardrail_id": guardrail,
        "text": sentence(argument) if reason is None else "Argument struck: " + reason,
        "weight": weight(argument, case) if reason is None else 0,
        "strict": argument.scheme_id in QUESTIONS and QUESTIONS[argument.scheme_id][2],
    }


def verify(argument, case, existing=(), kind="appraisal"):
    def strike(reason, guardrail):
        return result(argument, case, reason, guardrail)

    if argument.round not in (1, 2, 3):
        return strike("Round outside the fixed budget", "G11")
    if argument.action and argument.action not in (TRIAL if kind == "reading_trial" else APPRAISAL):
        return strike("Action is outside the closed menu", "G2")
    if bool(argument.action) == bool(argument.target):
        return strike("Choose exactly one conclusion", "G2")
    facts = [case.by_id(i) for i in argument.premises]
    if not facts or any(f is None for f in facts):
        return strike("Premise does not exist in the case file", "G14")
    kinds = {f.kind for f in facts}
    names = {f.name for f in facts}
    if argument.action in OFFERS:
        if "charge" in kinds:
            return strike("Charge cannot support a health offer", "G4")
        if "absence" in kinds:
            return strike("Missing evidence is not a weak battery", "G5")
        if "context" in kinds:
            return strike("Context cannot support an offer", "G6")
        if "shadow" in kinds and "measurement" not in kinds:
            return strike("Shadow cannot be the decision method", "G7")
        if "measurement" not in kinds:
            return strike("Offer support needs vehicle measurement evidence", "G7")
    if any(f.kind == "measurement" and f.provenance.get("pack") != case.pack for f in facts):
        return strike("Measurement belongs to another pack", "G9")
    # No arbitrary prose/number channel. Explicit params must point to an equal premise value.
    for name, value in argument.params.items():
        if not isinstance(value, dict) and not hasattr(value, "get"):
            return strike("Untraceable argument parameter", "G3")
        fact = case.by_id(value.get("fact_id"))
        if fact is None or fact.id not in argument.premises or fact.value != value.get("value"):
            return strike("Number is not traceable to a cited fact", "G3")
        if "amount" in name and fact.kind not in {"appraisal", "policy"}:
            return strike("Dollar amount has no permitted provenance", "G3")
    if argument.action:
        if argument.kind != "support" or argument.scheme_id not in CATALOGUE:
            return strike("Unknown support scheme", "G2")
        _, allowed, actions, _ = CATALOGUE[argument.scheme_id]
        if not kinds <= allowed:
            return strike(
                "Premise kind is not allowed by the scheme",
                "G4" if "charge" in kinds else "G6" if "context" in kinds else "G7",
            )
        if argument.action not in actions:
            return strike("Scheme cannot support that action", "G5" if "absence" in kinds else "G2")
        if argument.scheme_id.startswith("T"):
            trial_subjects = {f.subject_id for f in case.select(name="trial_eligible")}
            if any(f.subject_id not in trial_subjects for f in facts):
                return strike("Trial premises belong to a different reading", "G9")
            if kind != "reading_trial" or not {"trial_eligible"} <= names:
                return strike("Trial scheme requires the reading trial case", "G2")
            if argument.scheme_id == "T1" and not (
                case.find("trial_eligible") and "health" in names
            ):
                return strike("This reading is not eligible current-pack health", "G9")
            if argument.scheme_id == "T2" and not case.find("trial_concern"):
                return strike("No recorded concern supports retesting this reading", "G14")
            if argument.scheme_id == "T3" and case.find("trial_eligible"):
                return strike("An eligible reading is not a classification error", "G14")
        required = {
            "S1": {"health"},
            "S2": {"health", "health_slope"},
            "S3": {"shadow_agreement"},
            "S4": {"cohort_interval"},
            "S5": {"health", "warranty_verified", "warranty_days", "warranty_miles"},
            "S7": {"health", "health_interval"},
            "S8": {"evsi", "council_independent_test_cost"},
            "S9": {"unresolved_used_integrity"},
            "S10": {"health_quality"},
        }
        if not required.get(argument.scheme_id, set()) <= names:
            return strike("Scheme is missing required cited evidence", "G14")
        if argument.scheme_id == "S3" and case.find("shadow_agreement") != "disagree":
            return strike("No disagreement supports this shadow caution", "G7")
        if argument.scheme_id == "S4" and not case.find("cohort_interval"):
            return strike("No modeled context is available", "G6")
        if argument.scheme_id == "S9" and not case.find("unresolved_used_integrity"):
            return strike("No unresolved integrity premise", "G14")
        if argument.scheme_id == "S1":
            health = [f.value for f in facts if f.name == "health"]
            if not health:
                return strike("Measurement scheme requires a health observation", "G4")
            ref = case.find("reference_health")
            if argument.action == "offer_high" and max(health) < ref:
                return strike("Observed health does not support the high-health threshold", "G3")
            if argument.action == "offer_low" and min(health) >= ref:
                return strike("Observed health does not support the low-health threshold", "G3")
        if argument.scheme_id == "S2" and (
            case.find("health_slope") is None or case.find("warning_codes")
        ):
            return strike("Trend is not eligible", "G9")
        if argument.scheme_id == "S5" and not (
            case.find("warranty_verified")
            and (case.find("warranty_days", 0) or 0) > 0
            and (case.find("warranty_miles", 0) or 0) > 0
        ):
            return strike("Applicable warranty headroom is not verified", "G14")
        if argument.scheme_id == "S6" and not any(f.value is True for f in facts):
            return strike("Absence premise is not present", "G5")
        if argument.scheme_id == "S7" and not (
            case.find("health_interval")
            and case.find("health_interval")[0] < case.find("reference_health")
        ):
            return strike("No measured lower-bound downside", "G3")
        if argument.scheme_id == "S8" and not (
            case.find("evsi", 0) > case.find("council_independent_test_cost")
        ):
            return strike("Value of information does not exceed test cost", "G3")
        if (
            argument.scheme_id == "S10"
            and argument.action in OFFERS
            and case.find("health_quality") == "limited"
        ):
            return strike("Limited evidence does not support a stronger buyer claim", "G5")
    else:
        target = next((a for a in existing if a["id"] == argument.target and a["verified"]), None)
        if not target:
            return strike("Attack target does not exist or was struck", "G14")
        if argument.scheme_id not in QUESTIONS or argument.kind not in {
            "undercut",
            "rebut",
            "undermine",
        }:
            return strike("Unknown critical question", "G2")
        if not kinds <= QUESTIONS[argument.scheme_id][1]:
            return strike("Critical question has the wrong premise kind", "G14")
        target_facts = [case.by_id(i) for i in target["premises"]]
        shared = {f.subject_id for f in facts} & {f.subject_id for f in target_facts}
        global_question = argument.scheme_id in {
            "CQ_single",
            "CQ_warning",
            "CQ_quality",
            "CQ_context",
            "CQ_shadow",
            "CQ_voi",
        }
        if not shared and not global_question:
            return strike("Attack is unrelated to its target", "G14")
        name = argument.scheme_id
        required_question = {
            "CQ_voi": "evsi",
            "CQ_single": "independent_dates",
            "CQ_warning": "warning_codes",
            "CQ_quality": "health_quality",
            "CQ_context": "chemistry_verified",
            "CQ_shadow": "rate_prior_only",
        }
        if name in required_question and required_question[name] not in names:
            return strike("Critical question does not cite its asserted evidence", "G14")
        valid = {
            "CQ_voi": "council_independent_test_cost" in names
            and case.find("evsi") is not None
            and case.find("evsi") <= case.find("council_independent_test_cost")
            and target["scheme_id"] in {"S3", "S4", "S6", "S10"}
            and target["conclusion"].get("supports_action") == "test_before_final_offer",
            "CQ_trial": kind == "reading_trial"
            and target["scheme_id"] == "T1"
            and case.find("trial_concern")
            and (case.find("trial_hard_integrity") or not case.find("trial_corroborated")),
            "CQ_age": bool([f for f in facts if f.name == "age_days"])
            and min(f.value for f in facts if f.name == "age_days") > 365
            and target["scheme_id"] in {"S1", "S2", "S5", "S7", "S10"},
            "CQ_single": case.find("independent_dates", 0) < 2
            and target["scheme_id"] in {"S1", "S2", "S5", "S7", "S10"},
            "CQ_integrity": any(
                f.name in {"cross_vehicle_image", "vehicle_mismatch", "vin_mismatch"}
                and not f.value["resolved"]
                for f in facts
            )
            and target["scheme_id"] in {"S1", "S2", "S5", "S7", "S10"},
            "CQ_charge": any(f.name == "charge_capture_hint" for f in facts)
            and target["scheme_id"] == "S1",
            "CQ_method": any(
                f.name in {"measurement_method", "reference_basis"} and f.value == "unknown"
                for f in facts
            ),
            "CQ_warning": bool(case.find("warning_codes"))
            and target["scheme_id"] in {"S1", "S2", "S7", "S10"},
            "CQ_quality": case.find("health_quality") == "limited"
            and target["conclusion"].get("supports_action") == "offer_low",
            "CQ_context": case.find("chemistry_verified") is False and target["scheme_id"] == "S4",
            "CQ_shadow": case.find("rate_prior_only") is True and target["scheme_id"] == "S3",
        }[name]
        if not valid:
            return strike("Critical question does not apply to this target", "G14")
    return result(argument, case)
