"""Assemble pure advisory calculations for the existing vehicle read boundary."""

from .protocol import run_council
from .voi import compute_voi, with_voi
from .counterfactual import counterfactuals


def review(case, include_counterfactuals=True, scenario=None):
    information = compute_voi(case)
    enriched = with_voi(case, information)
    run = run_council(enriched)
    # Input freshness compares the original case; derived facts carry their own provenance.
    run["input_case_file_sha256"] = case.sha256
    run["case_file"] = enriched.data()
    run["kind"] = "appraisal"
    run["voi"] = information
    run["counterfactuals"] = (
        counterfactuals(case, run["decision"]["action"], scenario)
        if include_counterfactuals
        else {"status": "not_requested"}
    )
    return run
