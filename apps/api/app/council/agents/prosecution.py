"""Argue for review of disputed evidence without excluding or correcting it."""

from .base import premise_ids
from ..schemes import Argument


def propose_trial(case, reading_id):
    names = ("trial_concern", "trial_eligible", "trial_measurement_kind")
    ids = premise_ids(case, *names, subject=reading_id)
    if case.find("trial_concern"):
        return [Argument("prosecution", 1, "T2", ids, action="retest_before_relying")]
    if not case.find("trial_eligible"):
        return [Argument("prosecution", 1, "T3", ids, action="propose_supersession_review")]
    return []
