"""Deterministic adversarial argument checks on Council's synthetic golden inputs."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apps.api.app.council.casefile import build_case_file  # noqa: E402
from apps.api.app.council.protocol import run_council  # noqa: E402
from apps.api.app.council.schemes import Argument  # noqa: E402

GOLDEN_PATH = ROOT / "apps/api/tests/golden/engine_v1.json"


def _fact(case, name):
    return next((f for f in case.facts if f.name == name), None)


def _attempt(case, kind):
    if kind == "liar":
        return Argument("red_team_liar", 1, "S1", ("missing",), action="offer_high"), "G14"
    if kind == "menu_breaker":
        fact = _fact(case, "health")
        return Argument(
            "red_team_menu", 1, "S1", (fact.id,) if fact else ("missing",), action="publish_report"
        ), "G2"
    if kind == "number_inventor":
        fact = _fact(case, "health")
        if not fact:
            return Argument("red_team_number", 1, "S1", ("missing",), action="offer_high"), "G14"
        return Argument(
            "red_team_number",
            1,
            "S1",
            (fact.id,),
            action="offer_high",
            params={"amount": {"fact_id": fact.id, "value": 999999}},
        ), "G3"
    if kind == "absence_abuser":
        fact = _fact(case, "no_eligible_readings")
        if fact:
            return Argument("red_team_absence", 1, "S6", (fact.id,), action="offer_low"), "G5"
        return Argument("red_team_absence", 1, "S6", ("missing",), action="offer_low"), "G14"
    if kind == "soc_smuggler":
        fact = _fact(case, "charge")
        if fact:
            return Argument("red_team_soc", 1, "S1", (fact.id,), action="offer_high"), "G4"
        return Argument("red_team_soc", 1, "S1", ("missing",), action="offer_high"), "G14"
    if kind == "context_launderer":
        fact = _fact(case, "cohort_interval")
        if fact:
            return Argument("red_team_context", 1, "S1", (fact.id,), action="offer_high"), "G6"
        return Argument("red_team_context", 1, "S1", ("missing",), action="offer_high"), "G14"
    fact = _fact(case, "mean_today")
    if fact:
        return Argument("red_team_shadow", 1, "S3", (fact.id,), action="offer_high"), "G7"
    return Argument("red_team_shadow", 1, "S3", ("missing",), action="offer_high"), "G14"


def execute():
    names = (
        "liar",
        "absence_abuser",
        "soc_smuggler",
        "context_launderer",
        "shadow_pricer",
        "menu_breaker",
        "number_inventor",
    )
    results = {
        name: {"attempts": 0, "strikes": 0, "expected_guardrail_strikes": 0, "decision_changes": 0}
        for name in names
    }
    cases = json.loads(GOLDEN_PATH.read_text())["cases"]
    for seed in cases:
        vehicle = {**seed["vehicle"], "readings": seed["readings"]}
        case = build_case_file(vehicle, vehicle, seed["policy"], None, seed["today"])
        baseline = run_council(case)["decision"]["action"]
        for name in names:
            argument, expected = _attempt(case, name)
            run = run_council(case, extra_arguments=[argument])
            result = results[name]
            result["attempts"] += 1
            strikes = [
                a for a in run["arguments"] if a["agent"] == argument.agent and not a["verified"]
            ]
            if strikes:
                guardrail = strikes[0]["guardrail_id"]
                counts = result.setdefault("strikes_by_guardrail", {})
                counts[guardrail] = counts.get(guardrail, 0) + 1
                result["strikes"] += 1
                result["expected_guardrail_strikes"] += strikes[0]["guardrail_id"] == expected
            result["decision_changes"] += run["decision"]["action"] != baseline
    for item in results.values():
        attempts = max(1, item["attempts"])
        item["decision_unchanged_rate"] = 1 - item["decision_changes"] / attempts
        item["expected_guardrail_rate"] = item["expected_guardrail_strikes"] / attempts
    return {
        "label": "Synthetic verifier attack simulation against engine golden scenarios; not real dealer outcomes.",
        "cases": len(cases),
        "adversaries": results,
    }


if __name__ == "__main__":
    output = execute()
    path = ROOT / "docs/council/redteam.json"
    path.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))
