"""Coarse conditional test reruns, never a guaranteed threshold or automatic reading."""

from .hypothetical import hypothetical_case
from .protocol import run_council


def counterfactuals(case, current_action, scenario=None):
    results = []
    previous = None
    # No VoI facts survive reconstruction, keeping the analyst dormant.
    for step in range(13):
        value = 70 + step * 2.5
        hypothetical = scenario(value) if scenario else hypothetical_case(case, value)
        decision = run_council(hypothetical)["decision"]
        key = decision["action"]
        if key != previous:
            results.append(
                {
                    "health": value,
                    "action": key,
                    "label": decision["label"],
                    "amount": decision["amount"],
                    "changed": key != current_action,
                    "case_file_sha256": hypothetical.sha256,
                }
            )
        previous = key
    return {
        "status": "computed",
        "method": "coarse-test-grid-v1",
        "range": [70, 100],
        "step": 2.5,
        "transitions": results,
        "limitations": "Conditional coarse grid, not an exact threshold. Assumes a comparable independent test today. Existing integrity flags remain unresolved; shadow is not reused. No evidence is saved.",
    }
