from dataclasses import replace
import pytest

from apps.api.app.council.facts import Fact
from apps.api.app.council.schemes import Argument
from apps.api.app.council.verifier import verify
from apps.api.app.council.agents.base import premise_ids
from .conftest import case_for, vehicle


def arg(case, *names, **kwargs):
    return Argument(
        "adversary",
        1,
        kwargs.pop("scheme", "S1"),
        premise_ids(case, *names),
        action=kwargs.pop("action", "offer_high"),
        **kwargs,
    )


def test_valid_measurement_and_traceable_number(case):
    health = case.select(name="health")[-1]
    a = Argument(
        "seller_advocate",
        1,
        "S1",
        (health.id,),
        action="offer_high",
        params={"health": {"fact_id": health.id, "value": health.value}},
    )
    assert verify(a, case)["verified"]
    assert (
        verify(replace(a, params={"health": {"fact_id": health.id, "value": 999}}), case)[
            "guardrail_id"
        ]
        == "G3"
    )


@pytest.mark.parametrize(
    "kind,name,value,guard",
    [
        ("charge", "charge", 80, "G4"),
        ("absence", "no_eligible_readings", True, "G5"),
        ("context", "cohort_interval", [90, 95], "G6"),
        ("shadow", "mean_today", 95, "G7"),
    ],
)
def test_forbidden_offer_premises(case, kind, name, value, guard):
    f = Fact(kind, name, value, None, case.as_of, case.vehicle_id, "fixture", {"pack": case.pack})
    c = replace(case, facts=case.facts + (f,))
    a = Argument("adversary", 1, "S1", (f.id,), action="offer_low")
    assert verify(a, c)["guardrail_id"] == guard


def test_missing_premise_menu_and_old_pack(case):
    assert (
        verify(Argument("liar", 1, "S1", ("missing",), action="offer_high"), case)["guardrail_id"]
        == "G14"
    )
    assert verify(arg(case, "health", action="publish_report"), case)["guardrail_id"] == "G2"
    f = replace(case.select(name="health")[0], provenance={"pack": "old"})
    c = replace(case, facts=tuple(f if x.id == f.id else x for x in case.facts))
    assert (
        verify(Argument("liar", 1, "S1", (f.id,), action="offer_high"), c)["guardrail_id"] == "G9"
    )


def test_semantic_claims_require_matching_evidence(case):
    assert not verify(arg(case, "health", scheme="S2"), case)["verified"]
    c = case_for(vehicle(readings=[]))
    assert verify(arg(c, "no_eligible_readings", scheme="S6", action="hold_battery_claim"), c)[
        "verified"
    ]
    assert not verify(arg(c, "health_count", scheme="S9", action="test_before_final_offer"), c)[
        "verified"
    ]


def test_attack_target_relevance_and_applicability(case):
    oldest = min(case.select(name="health"), key=lambda f: f.as_of)
    target = verify(Argument("seller_advocate", 1, "S1", (oldest.id,), action="offer_high"), case)
    q = Argument(
        "skeptic",
        2,
        "CQ_age",
        tuple(f.id for f in case.select(name="age_days") if f.subject_id == oldest.subject_id),
        target=target["id"],
        kind="undercut",
    )
    assert verify(q, case, [target])["verified"]
    assert not verify(replace(q, target="missing"), case, [target])["verified"]
    q = replace(q, scheme_id="CQ_single", premises=premise_ids(case, "independent_dates"))
    assert not verify(q, case, [target])["verified"]
    q = replace(q, premises=premise_ids(case, "health_quality"))
    assert not verify(q, case, [target])["verified"]


def test_non_dollar_fact_cannot_be_rendered_as_dollars(case):
    h = case.select(name="health")[0]
    a = Argument(
        "inventor",
        1,
        "S1",
        (h.id,),
        action="offer_high",
        params={"amount": {"fact_id": h.id, "value": h.value}},
    )
    assert verify(a, case)["guardrail_id"] == "G3"


def test_unknown_valuation_and_hard_integrity_candidates():
    from apps.api.app.council.protocol import run_council

    assert (
        run_council(case_for(vehicle(included="unknown")))["decision"]["action"]
        == "resolve_valuation_basis"
    )
    v = vehicle()
    v["readings"][-1]["integrity"] = {"flags": [{"code": "cross_vehicle_image"}]}
    result = run_council(case_for(v))
    assert not set(result["decision"]["candidates"]) & {"offer_low", "offer_mid", "offer_high"}
    v["readings"][-1]["integrity"]["manager_override"] = {
        "actor": "manager",
        "reason": "Verified original diagnostic file",
    }
    assert "offer_mid" in run_council(case_for(v))["decision"]["candidates"]
