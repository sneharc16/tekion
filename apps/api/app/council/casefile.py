"""Allowlist structured facts from existing data. Never import routes or storage."""

import math
from datetime import date
from copy import deepcopy
from ..domain import assess, appraisal, eligible_points, ALLOWANCE
from .facts import CaseFile, Fact, digest
from .policy import policy_values
from .config import SOURCE_TIERS, VERSION

WARNINGS = {
    "Same-day readings disagree materially": "same_day_disagreement",
    "Unexplained change needs review": "unexplained_change",
    "Evidence is stale; obtain a current reading": "stale",
}
FLAG_CODES = frozenset(
    {
        "cross_vehicle_image",
        "prior_date_image",
        "photo_predates",
        "photo_after",
        "vehicle_mismatch",
        "vin_mismatch",
        "vin_uncertain",
        "uncertain_vin",
        "lamp_visible",
        "cluster_history",
        "cluster_typed",
        "cluster_unit",
    }
)
METHODS = frozenset({"BMS capacity estimate", "Measured usable energy"})
REFERENCES = frozenset({"Original usable capacity", "Documented replacement reference"})


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def vector(value, length=2):
    return (
        isinstance(value, (list, tuple)) and len(value) == length and all(number(v) for v in value)
    )


def build_case_file(
    vehicle_detail, valuation, policy, council_policy, today, *, forecast_pricing=None
):
    v = deepcopy(vehicle_detail)
    readings = v.get("readings", [])
    pack, vehicle = str(v["pack"]), str(v["id"])
    when = today if isinstance(today, date) else date.fromisoformat(today)
    clock = str(when)
    h = assess(readings, pack, when)
    eligible = eligible_points(readings, pack, when)
    base = valuation.get("base", v.get("base"))
    included = valuation.get("included", v.get("included", "unknown"))
    if not number(base) or base < 0 or included not in {"yes", "no", "unknown"}:
        raise ValueError("Invalid valuation")
    # Read only typed numeric coefficients; appraisal's label never enters facts.
    pricing = {k: policy[k] for k in ("reference_health", "dollars_per_point", "cap", "reserve")}
    if not all(number(x) and x >= 0 for x in pricing.values()):
        raise ValueError("Invalid appraisal policy")
    pricing["label"] = "Dealer demo policy"
    offer = appraisal(h, base, included, pricing, forecast_pricing)
    council = policy_values(council_policy)
    facts = []

    def add(
        kind, name, value, unit=None, subject=vehicle, as_of=clock, source="local-rule", tier=0
    ):
        facts.append(
            Fact(
                kind,
                name,
                value,
                unit,
                as_of,
                subject,
                source,
                {"rule_version": VERSION, "pack": pack},
                tier,
            )
        )

    if forecast_pricing is not None:
        add("policy", "forecast_pricing", True, source="forecast-pricing-v1")
    add("identity", "current_pack", pack)
    add("identity", "vehicle_revision", v.get("revision", 0) if number(v.get("revision", 0)) else 0)
    add("identity", "pricing_policy_version", digest(str(policy.get("version", "legacy"))))
    add("valuation", "battery_included", included)
    add("valuation", "base_value", base, "USD")
    add("appraisal", "base_offer", base, "USD", source="dealer-valuation")
    for key, value in pricing.items():
        if key != "label":
            add(
                "policy",
                key,
                value,
                "USD" if key in {"cap", "reserve", "dollars_per_point"} else "pp",
            )
    for key in ("independent_test_cost", "underpay_weight", "revision"):
        add(
            "policy",
            "council_" + key,
            council[key],
            "USD" if key == "independent_test_cost" else None,
        )
    for key in ("interval", "quality", "count", "slope", "age_days", "annual_miles"):
        add("assessment", "health_" + key, h.get(key), source="interval-v1")
    add(
        "assessment",
        "warning_codes",
        sorted({WARNINGS[w] for w in h["warnings"] if w in WARNINGS}),
        source="interval-v1",
    )
    add("appraisal", "offer_interval", offer["interval"], "USD", source="appraisal")
    for key in ("adjustment", "reserve"):
        add("appraisal", "offer_" + key, offer[key], "USD", source="appraisal")
    if offer["interval"]:
        lo, hi = offer["interval"]
        for key, value in (
            ("offer_low", lo),
            ("offer_mid", round((lo + hi) / 2)),
            ("offer_high", hi),
        ):
            add("appraisal", key, value, "USD", source="appraisal")
    if not h["count"]:
        add("absence", "no_eligible_readings", True)
    if not h["count"] or h.get("age_days", 0) > 365:
        add("absence", "no_recent_readings", True)
    used = set(h["input_ids"])
    hard_integrity = False
    for r in sorted(readings, key=lambda row: str(row.get("id", ""))):
        if r.get("pack") != pack:
            continue
        sid = str(r["id"])
        add(
            "identity",
            "reading_state",
            r.get("state")
            if r.get("state") in {"confirmed", "excluded", "superseded", "draft"}
            else "unknown",
            subject=sid,
        )
        add(
            "identity",
            "reading_kind",
            r.get("measurement")
            if r.get("measurement") in {"health", "charge", "ambiguous"}
            else "unknown",
            subject=sid,
        )
        source = r.get("source") if r.get("source") in SOURCE_TIERS else "Unknown source"
        tier = SOURCE_TIERS.get(source, 1)
        if sid in used:
            add("measurement", "health", r["value"], "pp", sid, r["date"], source, tier)
            add(
                "measurement",
                "measurement_method",
                r.get("method", "BMS capacity estimate")
                if r.get("method", "BMS capacity estimate") in METHODS
                else "unknown",
                subject=sid,
                as_of=r["date"],
                source=source,
                tier=tier,
            )
            add(
                "measurement",
                "reference_basis",
                r.get("reference_basis", "Original usable capacity")
                if r.get("reference_basis", "Original usable capacity") in REFERENCES
                else "unknown",
                subject=sid,
                as_of=r["date"],
                source=source,
                tier=tier,
            )
            add(
                "measurement",
                "source_allowance",
                ALLOWANCE.get(source, 4),
                "pp",
                sid,
                r["date"],
                source,
                tier,
            )
            add(
                "measurement",
                "age_days",
                (when - date.fromisoformat(r["date"])).days,
                "days",
                sid,
                r["date"],
                source,
                tier,
            )
            if number(r.get("miles")):
                add(
                    "measurement",
                    "odometer_miles",
                    round(r["miles"], 6),
                    "mi",
                    sid,
                    r["date"],
                    source,
                    tier,
                )
        elif r.get("measurement") == "charge" and number(r.get("value")) and 0 <= r["value"] <= 100:
            add("charge", "charge", r["value"], "percent", sid)
        integrity = r.get("integrity", {})
        # Existing manager override is explicit resolution; arbitrary notes do not resolve flags.
        override = integrity.get("manager_override", {})
        resolved = (
            isinstance(override, dict)
            and override.get("actor") == "manager"
            and len(str(override.get("reason", "")).strip()) >= 10
        )
        for flag in integrity.get("flags", []):
            code = flag.get("code")
            if code not in FLAG_CODES:
                continue
            add(
                "integrity",
                code,
                {"resolved": resolved, "used_by_assessment": sid in used},
                subject=sid,
            )
            if (
                sid in used
                and not resolved
                and code in {"cross_vehicle_image", "vehicle_mismatch", "vin_mismatch"}
            ):
                hard_integrity = True
        # Only typed assist kinds are used; no OCR/transcript/source_text or wording.
        assist = r.get("assist", {})
        proposal = assist.get("proposed_fields", {})
        if isinstance(proposal, dict) and proposal.get("measurement") == "charge":
            add("charge", "charge_capture_hint", True, subject=sid)
    add("integrity", "unresolved_used_integrity", hard_integrity)
    # Eligible method selection is copied as safe normalized input metadata, not raw readings.
    add("assessment", "independent_dates", len(eligible["points"]), source="interval-v1")
    shadow = v.get("shadow", {})
    if shadow.get("status") == "estimated":
        raw = shadow.get("raw", {})
        if (
            number(raw.get("mean"))
            and vector(raw.get("covariance"), 3)
            and raw["covariance"][0] >= 0
        ):
            add("shadow", "shadow_raw_mean", raw["mean"], "pp", source="kalman-v2-shadow")
            add(
                "shadow",
                "shadow_variance",
                raw["covariance"][0],
                "pp_squared",
                source="kalman-v2-shadow",
            )
        for key in ("mean_today", "rate_mean", "rate_sd", "p_below_80_in_24m"):
            if number(shadow.get(key)):
                add("shadow", key, shadow[key], source="kalman-v2-shadow")
        for key in ("interval80", "interval95"):
            if vector(shadow.get(key)):
                add("shadow", key, shadow[key], source="kalman-v2-shadow")
        if shadow.get("agreement") in {"agree", "partial", "disagree", "unavailable"}:
            add("shadow", "shadow_agreement", shadow["agreement"], source="kalman-v2-shadow")
        add(
            "shadow",
            "rate_prior_only",
            shadow.get("rate_basis") == "prior only",
            source="kalman-v2-shadow",
        )
        for row in shadow.get("innovations", []):
            if row.get("id") in used and row.get("flagged") is True:
                add(
                    "shadow",
                    "innovation_flagged",
                    True,
                    subject=row["id"],
                    source="kalman-v2-shadow",
                )
    context = v.get("cohort", {})
    if context.get("status") == "context" and vector(context.get("interval")):
        add("context", "cohort_interval", context["interval"], "pp", source="cohort-v1")
        add(
            "context",
            "chemistry_verified",
            context.get("proxy", {}).get("basis") != "unverified proxy"
            and bool(context.get("proxy", {}).get("basis")),
            source="cohort-v1",
        )
    warranty = v.get("warranty", {})
    rule = warranty.get("rule") or {}
    add(
        "warranty",
        "warranty_verified",
        rule.get("status") == "verified" and v.get("year") in rule.get("years", []),
    )
    if number(warranty.get("time_remaining")):
        add("warranty", "warranty_days", warranty["time_remaining"], "days")
    if number(warranty.get("miles_remaining")):
        add("warranty", "warranty_miles", warranty["miles_remaining"], "mi")
    # Duplicate identical flags have one fact, independent of their input ordering.
    by_id = {f.id: f for f in facts}
    return CaseFile(vehicle, pack, clock, tuple(by_id.values()))


def current_case_hash(
    vehicle_detail, valuation, policy, council_policy, today, *, forecast_pricing=None
):
    """Pure hash helper; the existing API obtains state, never this package."""
    return build_case_file(vehicle_detail, valuation, policy, council_policy, today).sha256
