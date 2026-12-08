"""Walton-style scheme catalogue and critical questions, not conversational persuasion."""

from dataclasses import dataclass, field
from .facts import freeze, thaw, digest
from .actions import OFFERS

CATALOGUE = {
    "T1": (
        "Reading defense",
        {"measurement", "assessment"},
        {"rely_on_reading"},
        "This eligible current-pack observation can be considered with its recorded limitations.",
    ),
    "T2": (
        "Reading concern",
        {"assessment"},
        {"retest_before_relying"},
        "A recorded conflict or integrity concern warrants another measurement.",
    ),
    "T3": (
        "Correction review",
        {"assessment"},
        {"propose_supersession_review"},
        "This entry is not eligible health evidence. Review its classification through the existing correction flow.",
    ),
    "S1": (
        "Measurement",
        {"measurement", "assessment", "appraisal", "policy"},
        OFFERS,
        "A confirmed current-pack reading supports this offer position.",
    ),
    "S2": (
        "Trend",
        {"measurement", "assessment", "appraisal", "policy"},
        OFFERS,
        "The eligible longitudinal trend supports this offer position.",
    ),
    "S3": (
        "Shadow model",
        {"shadow", "assessment"},
        {"test_before_final_offer"},
        "The shadow model raises a question that another measurement could resolve.",
    ),
    "S4": (
        "Cohort expectation",
        {"context", "assessment"},
        {"test_before_final_offer"},
        "Modeled context suggests checking consistency, not changing the price.",
    ),
    "S5": (
        "Warranty",
        {"warranty", "measurement", "assessment", "appraisal"},
        {"offer_mid"},
        "Verified coverage and vehicle evidence provide context for a measured offer.",
    ),
    "S6": (
        "Absence",
        {"absence"},
        {"hold_battery_claim", "test_before_final_offer"},
        "Evidence is missing or stale. That does not establish a weak battery.",
    ),
    "S7": (
        "Downside",
        {"measurement", "assessment", "appraisal", "policy"},
        {"offer_low", "test_before_final_offer"},
        "The observed health interval leaves measured downside to consider.",
    ),
    "S8": (
        "Value of information",
        {"policy", "assessment", "shadow", "context"},
        {"test_before_final_offer"},
        "Under the stated assumptions, a test can reduce expected decision loss.",
    ),
    "S9": (
        "Integrity",
        {"integrity", "charge"},
        {"test_before_final_offer"},
        "An evidence-integrity question should be resolved before relying on this reading.",
    ),
    "S10": (
        "Disclosure",
        {"assessment", "measurement", "warranty", "appraisal"},
        {"offer_high", "offer_mid", "test_before_final_offer"},
        "The offer should be consistent with what the evidence can support in a buyer report.",
    ),
}
QUESTIONS = {
    "CQ_voi": (
        "Test cost",
        {"policy"},
        False,
        "The computed information value does not exceed the demo test cost.",
    ),
    "CQ_trial": (
        "Disputed reading corroboration",
        {"assessment"},
        True,
        "The disputed observation lacks independent corroboration or has unresolved integrity.",
    ),
    "CQ_age": (
        "Reading freshness",
        {"measurement"},
        False,
        "The supporting observation is old; obtain a current reading.",
    ),
    "CQ_single": (
        "Independent corroboration",
        {"assessment", "measurement"},
        False,
        "A single independent date has limited corroboration.",
    ),
    "CQ_integrity": (
        "Unresolved integrity",
        {"integrity"},
        True,
        "An unresolved integrity flag undercuts reliance on this observation.",
    ),
    "CQ_charge": (
        "Charge classification",
        {"charge"},
        True,
        "The capture contains a charge classification that cannot support health.",
    ),
    "CQ_method": (
        "Known health method",
        {"measurement"},
        True,
        "The method or reference does not establish comparable health.",
    ),
    "CQ_warning": (
        "Conflicting observations",
        {"assessment"},
        False,
        "The decision engine flags conflicting evidence; investigate before pricing.",
    ),
    "CQ_quality": (
        "Downside evidence",
        {"assessment"},
        False,
        "Limited evidence does not justify treating the low end as established health.",
    ),
    "CQ_context": (
        "Context limitation",
        {"context"},
        False,
        "An unverified chemistry proxy weakens this consistency claim.",
    ),
    "CQ_shadow": (
        "Rate prior",
        {"shadow"},
        False,
        "The rate is driven by a prior, so it does not establish a measured trend.",
    ),
}


@dataclass(frozen=True)
class Argument:
    agent: str
    round: int
    scheme_id: str
    premises: tuple[str, ...]
    action: str | None = None
    target: str | None = None
    kind: str = "support"
    params: object = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, "premises", tuple(sorted(set(self.premises))))
        object.__setattr__(self, "params", freeze(self.params))

    @property
    def id(self):
        return "A" + digest(self.data(include_id=False))[:20]

    def data(self, include_id=True):
        out = {
            "agent": self.agent,
            "round": self.round,
            "scheme_id": self.scheme_id,
            "premises": list(self.premises),
            "conclusion": {"supports_action": self.action}
            if self.action
            else {"attacks_argument_id": self.target},
            "kind": self.kind,
            "params": thaw(self.params),
        }
        if include_id:
            out["id"] = self.id
        return out


def sentence(argument):
    if argument.scheme_id in CATALOGUE:
        return CATALOGUE[argument.scheme_id][3]
    return QUESTIONS[argument.scheme_id][3]


def weight(argument, case):
    facts = [case.by_id(i) for i in argument.premises]
    measurements = [f for f in facts if f and f.kind == "measurement"]
    if argument.scheme_id in QUESTIONS:
        return {
            "CQ_single": 1.0,
            "CQ_age": 3.0,
            "CQ_quality": 3.0,
            "CQ_warning": 4.0,
            "CQ_context": 2.0,
            "CQ_shadow": 2.0,
        }.get(argument.scheme_id, 5.0)
    tier = max((f.tier for f in measurements), default=2)
    ages = [
        f.value
        for f in case.facts
        if f.name == "age_days" and any(x.subject_id == f.subject_id for x in measurements)
    ]
    factor = 1 if not ages or min(ages) <= 90 else 0.8 if min(ages) <= 365 else 0.4
    corroboration = 0.5 if case.find("independent_dates", 0) >= 2 and measurements else 0
    return round(tier * factor + corroboration, 3)
