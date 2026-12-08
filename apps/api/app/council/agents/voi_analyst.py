"""Request a test only when a computed information value supports its demo cost."""

from .base import support, premise_ids
from ..schemes import Argument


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


def examine(case, existing):
    if case.find("evsi") is None or case.find("evsi") > case.find("council_independent_test_cost"):
        return []
    return [
        Argument(
            "voi_analyst",
            2,
            "CQ_voi",
            premise_ids(case, "evsi", "council_independent_test_cost"),
            target=a["id"],
            kind="undercut",
        )
        for a in existing
        if a["verified"]
        and a["scheme_id"] in {"S3", "S4", "S6", "S10"}
        and a["conclusion"].get("supports_action") == "test_before_final_offer"
    ]
