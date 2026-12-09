"""Defend supported observations, including unusual but independently corroborated ones."""

from .base import premise_ids
from ..schemes import Argument


def propose_trial(case, reading_id):
    if not case.find("trial_eligible"):
        return []
    return [
        Argument(
            "defense",
            1,
            "T1",
            premise_ids(case, "health", "trial_eligible", "trial_corroborated", subject=reading_id),
            action="rely_on_reading",
        )
    ]
