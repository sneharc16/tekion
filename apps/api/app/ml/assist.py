"""Freeze proposals for audit and compute counters solely from stored records."""

FIELDS = ("value", "measurement", "date", "odometer", "unit", "source", "method")


def proposal(run_id, provider, candidate, versions):
    return {
        "run_id": run_id,
        "provider": provider,
        "model_versions": versions,
        "proposed_fields": {
            k: candidate[k]
            for k in FIELDS
            if candidate.get(k) is not None
            and (k != "measurement" or candidate.get("value") is not None)
        },
        "accepted_unchanged": {},
    }


def confirmed(assist, reading):
    return {
        **assist,
        "accepted_unchanged": {
            k: reading.get(k) == v for k, v in assist["proposed_fields"].items()
        },
    }


def summary(vision_runs, scan_logs, drafts, readings):
    proposals = sum(
        len(proposal("", "", r.get("candidate", {}), [])["proposed_fields"]) for r in vision_runs
    ) + sum(
        sum(
            k in FIELDS and v is not None
            for k, v in r.get("result", {}).get("candidate", {}).items()
        )
        for r in scan_logs
    )
    accepted = edited = 0
    for r in readings:
        for value in r.get("assist", {}).get("accepted_unchanged", {}).values():
            accepted += value is True
            edited += value is False
    # A confirmed draft and its reading are the same operation; count its private flags once.
    unique = {r["id"]: r for r in drafts}
    unique.update({r["id"]: r for r in readings})
    return {
        "proposals_made": proposals,
        "fields_accepted_unchanged": accepted,
        "fields_edited": edited,
        "accepted_unchanged_percent": round(100 * accepted / (accepted + edited), 1)
        if accepted + edited
        else None,
        "soc_traps_caught": sum(
            any(f.get("name") == "charge" for f in r.get("fields", [])) for r in vision_runs
        ),
        "integrity_flags_raised": sum(
            len(r.get("integrity", {}).get("flags", [])) for r in unique.values()
        ),
        "basis": "Stored dealer proposals and confirmed fields; counters are not model accuracy",
    }
