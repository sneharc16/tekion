"""Request a test only when a computed information value supports its demo cost."""

from .base import support


def propose(case):
    if case.find("evsi", 0) > case.find("council_independent_test_cost"):
        return [
            support(
                "voi_analyst",
                case,
                "S8",
                "test_before_final_offer",
                "evsi",
                "council_independent_test_cost",
            )
        ]
    return []
