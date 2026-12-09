"""A deterministic judge: grounded arguments win, not agents or votes."""

from .actions import candidates, amount, LABELS, TIE_ORDER
from .config import ADVISORY


def judge(case, arguments, labelling, positions):
    allowed = candidates(case)
    scores = {action: 0.0 for action in sorted(allowed)}
    for argument in arguments:
        action = argument["conclusion"].get("supports_action")
        if labelling.get(argument["id"]) == "IN" and action in allowed:
            scores[action] += argument["weight"]
    supported = [action for action in allowed if scores[action] > 0]
    if allowed == {"resolve_valuation_basis"}:
        winner = "resolve_valuation_basis"
    elif supported:
        winner = min(
            supported,
            key=lambda action: (
                -scores[action],
                case.find("expected_loss_" + action, float("inf")),
                TIE_ORDER.index(action),
            ),
        )
    else:
        winner = (
            "test_before_final_offer"
            if case.find("health_quality") == "limited" or case.find("unresolved_used_integrity")
            else "hold_battery_claim"
        )
    ordered = sorted((scores[a] for a in supported), reverse=True)
    contested = (
        any(
            labelling.get(a["id"]) == "UNDEC"
            and a["conclusion"].get("supports_action") in allowed - {winner}
            for a in arguments
        )
        or len(ordered) > 1
        and ordered[0] - ordered[1] < 1
    )
    dissent = []
    for agent, position in sorted(positions.items()):
        if position and position != winner:
            retained = [
                a["id"]
                for a in arguments
                if a["agent"] == agent
                and a["conclusion"].get("supports_action") == position
                and labelling.get(a["id"]) in {"IN", "UNDEC"}
            ]
            if retained:
                dissent.append({"agent": agent, "action": position, "arguments": retained})
    return {
        "action": winner,
        "label": LABELS[winner],
        "amount": amount(case, winner),
        "provisional": winner == "test_before_final_offer",
        "confidence": "contested" if contested else "clear",
        "scores": scores,
        "candidates": sorted(allowed),
        "dissent": dissent,
        "advisory": ADVISORY,
    }
