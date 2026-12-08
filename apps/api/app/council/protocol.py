"""Bounded blind filing, cross-examination and evidence-gated position revision."""

from itertools import islice
from random import Random
from .agents import AGENTS, MANDATES
from .agents.base import preferred
from .config import VERSION, SCHEMES_VERSION, JUDGE_VERSION, MAX_ARGUMENTS, MAX_AGENT_ARGUMENTS
from .framework import framework
from .judge import judge
from .verifier import verify


def revise_position(agent, old, proposed, arguments, labels, defeats):
    if old == proposed or proposed is None:
        return old, None
    supports = {
        a["id"]
        for a in arguments
        if a["agent"] == agent and a["conclusion"].get("supports_action") == old
    }
    justified = any(target in supports and labels.get(attack) == "IN" for attack, target in defeats)
    if not justified:
        return old, {
            "agent": agent,
            "guardrail_id": "G12",
            "message": "Position change without new evidence",
        }
    eligible = any(
        a["agent"] == agent
        and a["conclusion"].get("supports_action") == proposed
        and labels.get(a["id"]) == "IN"
        for a in arguments
    )
    return (proposed, None) if eligible else (old, None)


def run_council(case, *, seed=13, agent_order=None, extra_arguments=()):
    names = list(agent_order or sorted(AGENTS))
    if set(names) != set(AGENTS) or len(names) != len(AGENTS):
        raise ValueError("Agent order must contain each agent once")
    Random(seed).shuffle(names)
    arguments, events, positions = [], [], {}
    counts = {}

    def file(argument, existing):
        key = (argument.agent, argument.round)
        if counts.get(key, 0) >= MAX_AGENT_ARGUMENTS or len(arguments) >= MAX_ARGUMENTS:
            event = {
                "agent": argument.agent,
                "round": argument.round,
                "guardrail_id": "G11",
                "message": "Argument budget reached; judging retained arguments",
            }
            if event not in events:
                events.append(event)
            return
        counts[key] = counts.get(key, 0) + 1
        arguments.append(verify(argument, case, existing))

    # Every agent sees only the case, never another agent's first-round position.
    blind = {name: AGENTS[name].propose(case) for name in names}
    for name in sorted(blind):
        positions[name] = preferred(blind[name])
        for argument in blind[name]:
            file(argument, ())
    round_one = tuple(arguments)
    for name in sorted(names):
        examine = getattr(AGENTS[name], "examine", None)
        if examine:
            for argument in examine(case, round_one):
                file(argument, round_one)
    # Adversaries cannot impersonate a trusted agent or consume its filing budget.
    for argument in islice(extra_arguments, MAX_ARGUMENTS + 1):
        if argument.agent in AGENTS:
            events.append(
                {
                    "agent": argument.agent,
                    "guardrail_id": "G14",
                    "message": "Untrusted filing cannot impersonate a Council agent",
                }
            )
            continue
        file(argument, tuple(arguments))
    labels, defeats = framework(arguments)
    # Round three may select an already-filed surviving support, only after an IN defeat.
    revisions = []
    for name in sorted(names):
        surviving = [
            a
            for a in arguments
            if a["agent"] == name
            and labels.get(a["id"]) == "IN"
            and a["conclusion"].get("supports_action")
        ]
        proposed = surviving[0]["conclusion"]["supports_action"] if surviving else positions[name]
        before = positions[name]
        positions[name], violation = revise_position(
            name, before, proposed, arguments, labels, defeats
        )
        if violation:
            events.append(violation)
        revisions.append({"agent": name, "before": before, "after": positions[name]})
    arguments.sort(key=lambda a: (a["round"], a["agent"], a["id"]))
    return {
        "case_file_sha256": case.sha256,
        "config_version": VERSION,
        "schemes_version": SCHEMES_VERSION,
        "judge_version": JUDGE_VERSION,
        "provider": "deterministic-rules",
        "seed": seed,
        "rounds": 3,
        "agents": MANDATES,
        "arguments": arguments,
        "labelling": labels,
        "defeats": defeats,
        "positions": positions,
        "revisions": revisions,
        "budget_events": sorted(
            events, key=lambda event: (event["agent"], event.get("round", 0), event["guardrail_id"])
        ),
        "decision": judge(case, arguments, labels, positions),
    }
