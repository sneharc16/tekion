"""Reading-level advisory review. Never calls exclusion or supersession operations."""

from dataclasses import replace
from datetime import date
from .facts import Fact
from .schemes import Argument
from .agents import prosecution, defense
from .agents.base import premise_ids
from .framework import framework
from .verifier import verify
from .config import ADVISORY, VERSION, SCHEMES_VERSION, JUDGE_VERSION
from .actions import LABELS


def trial_case(case, reading_id):
    target = next(
        (f for f in case.select(name="reading_state") if f.subject_id == reading_id), None
    )
    if target is None:
        raise ValueError("Reading is not part of the current pack case file")
    health = next((f for f in case.select(name="health") if f.subject_id == reading_id), None)
    flags = [
        f
        for f in case.select(kind="integrity")
        if f.subject_id == reading_id and not f.value.get("resolved", False)
    ]
    innovation = any(f.subject_id == reading_id for f in case.select(name="innovation_flagged"))
    concern = bool(flags or innovation or case.find("warning_codes"))
    corroborated = False
    if health:
        allowances = {f.subject_id: f.value for f in case.select(name="source_allowance")}
        for other in case.select(name="health"):
            days = abs((date.fromisoformat(other.as_of) - date.fromisoformat(health.as_of)).days)
            if (
                other.subject_id != reading_id
                and 0 < days <= 90
                and other.source == "Independent test"
                and abs(other.value - health.value)
                <= allowances[health.subject_id] + allowances[other.subject_id]
            ):
                corroborated = True
    hard = any(f.name in {"cross_vehicle_image", "vin_mismatch", "vehicle_mismatch"} for f in flags)
    kind = next(
        (f.value for f in case.select(name="reading_kind") if f.subject_id == reading_id), "unknown"
    )
    values = {
        "trial_eligible": bool(health),
        "trial_concern": concern,
        "trial_corroborated": corroborated,
        "trial_hard_integrity": hard,
        "trial_measurement_kind": kind,
    }
    new = tuple(
        Fact(
            "assessment",
            name,
            value,
            None,
            case.as_of,
            reading_id,
            "reading-trial-v1",
            {"rule_version": "reading-trial-v1", "pack": case.pack},
        )
        for name, value in values.items()
    )
    return replace(case, facts=case.facts + new)


def run_trial(case, reading_id):
    c = trial_case(case, reading_id)
    proposals = prosecution.propose_trial(c, reading_id) + defense.propose_trial(c, reading_id)
    arguments = [verify(a, c, kind="reading_trial") for a in proposals]
    defense_arg = next((a for a in arguments if a["agent"] == "defense" and a["verified"]), None)
    if (
        defense_arg
        and c.find("trial_concern")
        and (c.find("trial_hard_integrity") or not c.find("trial_corroborated"))
    ):
        question = Argument(
            "evidence_skeptic",
            2,
            "CQ_trial",
            premise_ids(
                c, "trial_concern", "trial_corroborated", "trial_hard_integrity", subject=reading_id
            ),
            target=defense_arg["id"],
            kind="undercut",
        )
        arguments.append(verify(question, c, arguments, kind="reading_trial"))
    labels, defeats = framework(arguments)
    supports = {}
    for a in arguments:
        action = a["conclusion"].get("supports_action")
        if action and labels.get(a["id"]) == "IN":
            supports[action] = supports.get(action, 0) + a["weight"]
    if c.find("trial_hard_integrity"):
        supports.pop("rely_on_reading", None)
    order = (
        "retest_before_relying",
        "propose_supersession_review",
        "propose_exclusion_review",
        "rely_on_reading",
    )
    action = (
        min(supports, key=lambda a: (-supports[a], order.index(a)))
        if supports
        else "retest_before_relying"
    )
    dissent = [
        {"agent": a["agent"], "action": a["conclusion"]["supports_action"], "arguments": [a["id"]]}
        for a in arguments
        if a["conclusion"].get("supports_action") not in {None, action}
        and labels.get(a["id"]) in {"IN", "UNDEC"}
    ]
    return {
        "kind": "reading_trial",
        "reading_id": reading_id,
        "case_file_sha256": case.sha256,
        "trial_case_sha256": c.sha256,
        "config_version": VERSION,
        "schemes_version": SCHEMES_VERSION,
        "judge_version": JUDGE_VERSION,
        "provider": "deterministic-rules",
        "rounds": 3,
        "arguments": arguments,
        "labelling": labels,
        "defeats": defeats,
        "budget_events": [],
        "decision": {
            "action": action,
            "label": LABELS[action],
            "amount": None,
            "advisory": ADVISORY,
            "confidence": "contested" if dissent else "clear",
            "dissent": dissent,
        },
    }
