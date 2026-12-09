"""Deterministic stakeholder mandates, each with an independent blind position."""

from . import seller_advocate, desk_risk, evidence_skeptic, next_owner, voi_analyst

AGENTS = {
    "seller_advocate": seller_advocate,
    "desk_risk": desk_risk,
    "evidence_skeptic": evidence_skeptic,
    "next_owner": next_owner,
    "voi_analyst": voi_analyst,
}
MANDATES = {
    "seller_advocate": "Prevent discounts unsupported by vehicle evidence.",
    "desk_risk": "Protect against measured downside.",
    "evidence_skeptic": "Challenge validity and corroboration without a preferred offer.",
    "next_owner": "Keep future buyer claims supportable.",
    "voi_analyst": "Compare information value with the stated test cost.",
}
