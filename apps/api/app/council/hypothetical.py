"""Reconstruct only typed eligible observations for read-only hypothetical calculations."""

from dataclasses import replace
from collections.abc import Mapping
from datetime import date
from ..domain import assess, appraisal
from .facts import Fact
from .casefile import build_case_file


def readings_from(case):
    rows = []
    for fact in case.select(kind="measurement", name="health"):
        related = {f.name: f.value for f in case.facts if f.subject_id == fact.subject_id}
        rows.append(
            {
                "id": fact.subject_id,
                "pack": case.pack,
                "state": "confirmed",
                "measurement": "health",
                "basis": "usable capacity",
                "value": fact.value,
                "date": fact.as_of,
                "source": fact.source,
                "miles": related.get("odometer_miles", 0),
                "method": related.get("measurement_method", "BMS capacity estimate"),
                "reference_basis": related.get("reference_basis", "Original usable capacity"),
            }
        )
    return rows


def pricing_from(case):
    return {
        **{k: case.find(k) for k in ("reference_health", "dollars_per_point", "cap", "reserve")},
        "label": "Dealer demo policy",
    }


def hypothetical_reading(case, value):
    return {
        "id": "hypothetical-independent-test",
        "pack": case.pack,
        "state": "confirmed",
        "measurement": "health",
        "basis": "usable capacity",
        "value": max(0, min(100, value)),
        "date": case.as_of,
        "source": "Independent test",
        "miles": max((f.value for f in case.select(name="odometer_miles")), default=0),
        # Conditional scenario explicitly assumes comparable method/reference.
        "method": next(
            (f.value for f in case.select(name="measurement_method")), "BMS capacity estimate"
        ),
        "reference_basis": next(
            (f.value for f in case.select(name="reference_basis")), "Original usable capacity"
        ),
    }


def hypothetical_offer(case, value):
    rows = readings_from(case) + [hypothetical_reading(case, value)]
    health = assess(rows, case.pack, date.fromisoformat(case.as_of))
    return appraisal(
        health, case.find("base_value"), case.find("battery_included"), pricing_from(case)
    )


def hypothetical_case(case, value):
    rows = readings_from(case) + [hypothetical_reading(case, value)]
    # Retain unresolved integrity; an additional reading does not resolve it.
    for row in rows:
        flags = [
            f
            for f in case.select(kind="integrity")
            if f.subject_id == row["id"] and isinstance(f.value, Mapping)
        ]
        if flags:
            row["integrity"] = {
                "flags": [{"code": f.name} for f in flags if not f.value.get("resolved", False)]
            }
    v = {
        "id": case.vehicle_id,
        "pack": case.pack,
        "base": case.find("base_value"),
        "included": case.find("battery_included"),
        "readings": rows,
    }
    changed = build_case_file(
        v,
        v,
        pricing_from(case),
        {
            "independent_test_cost": case.find("council_independent_test_cost"),
            "underpay_weight": case.find("council_underpay_weight"),
        },
        case.as_of,
    )
    # Preserve existing warranty/context, but do not reuse a stale shadow posterior.
    retained = tuple(f for f in case.facts if f.kind in {"warranty", "context"})
    names = {(f.kind, f.name, f.subject_id) for f in retained}
    return replace(
        changed,
        facts=tuple(f for f in changed.facts if (f.kind, f.name, f.subject_id) not in names)
        + retained,
    )


def derived_fact(case, name, value, unit=None, source="council-voi-v1"):
    return Fact(
        "policy",
        name,
        value,
        unit,
        case.as_of,
        case.vehicle_id,
        source,
        {
            "rule_version": source,
            "case_file_sha256": case.sha256,
            "basis": "Derived scenario under dealer and Council demo assumptions",
        },
    )
