from dataclasses import replace
from hypothesis import given, settings, strategies as st

from apps.api.app.council.protocol import run_council, revise_position
from apps.api.app.council.agents import AGENTS
from apps.api.app.council.schemes import Argument
from apps.api.app.council.actions import APPRAISAL
from .conftest import case_for, vehicle


@given(st.permutations(list(AGENTS)), st.permutations(range(4)))
@settings(max_examples=30, deadline=None)
def test_agent_and_reading_order_invariance(order, reading_order):
    v = vehicle()
    baseline = run_council(case_for(v))
    v["readings"] = [v["readings"][i] for i in reading_order]
    assert run_council(case_for(v), agent_order=order) == baseline


def test_no_writes_and_deterministic_output(monkeypatch, case):
    from apps.api.app import store

    def forbidden(*args, **kwargs):
        raise AssertionError("Council attempted a write")

    monkeypatch.setattr(store, "put", forbidden)
    first = run_council(case)
    assert run_council(case) == first
    assert first["decision"]["advisory"] == "Advisory. The decision is yours."
    assert first["decision"]["action"] in APPRAISAL
    amount = first["decision"]["amount"]
    assert amount is None or amount in [f.value for f in case.select(kind="appraisal")]


def test_bounded_filibuster_and_impersonation(case):
    liar = Argument("filibuster", 1, "S1", ("missing",), action="offer_high")
    extra = [replace(liar, params={"index": i}) for i in range(1000)]
    before = run_council(case)
    after = run_council(case, extra_arguments=extra)
    assert after["decision"] == before["decision"]
    assert len(after["arguments"]) <= 200
    assert any(e["guardrail_id"] == "G11" for e in after["budget_events"])
    assert sum(a["agent"] == "filibuster" for a in after["arguments"]) <= 8
    impostor = replace(liar, agent="seller_advocate")
    assert run_council(case, extra_arguments=[impostor])["decision"] == before["decision"]


def test_position_change_requires_in_attack(case):
    run = run_council(case)
    actual, event = revise_position(
        "seller_advocate", "offer_high", "offer_low", run["arguments"], run["labelling"], []
    )
    assert actual == "offer_high" and event["guardrail_id"] == "G12"


def test_blind_first_round_receives_only_case(monkeypatch, case):
    received = []
    for name, module in AGENTS.items():
        original = module.propose

        def proposal(c, original=original):
            received.append(c)
            return original(c)

        monkeypatch.setattr(module, "propose", proposal)
    run_council(case)
    assert received == [case] * len(AGENTS)
