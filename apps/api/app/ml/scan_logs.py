"""Bounded CSV parsing; all returned values are editable evidence proposals."""

import csv
import hashlib
import io
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from .config import SCAN, SCAN_VERSION

PRESETS = json.loads(Path(__file__).with_name("log_presets.json").read_text())
FIELDS = {
    "timestamp",
    "soh",
    "soc",
    "voltage",
    "current",
    "charge_kwh",
    "discharge_kwh",
    "charge_ah",
    "discharge_ah",
    "odometer",
    "min_cell_v",
    "max_cell_v",
    "min_temp_c",
    "max_temp_c",
}
CHARGE_LABEL = re.compile(r"\b(soc|charge|charging|battery level)\b", re.I)


def number(value):
    try:
        parsed = float(value.strip().replace(",", ""))
        return parsed if math.isfinite(parsed) else None
    except (ValueError, AttributeError):
        return None


def parse(content, mapping=None, odometer_unit=None):
    if len(content) > 5 * 1024 * 1024:
        raise ValueError("CSV must be under 5 MB")
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Upload a UTF-8 CSV file") from exc
    if any(ord(c) < 32 and c not in "\t\r\n" for c in text):
        raise ValueError("CSV contains unsupported binary/control characters")
    try:
        reader = csv.reader(io.StringIO(text), strict=True)
        headers = next(reader)
        if (
            not 1 <= len(headers) <= 64
            or any(not h.strip() or len(h) > 100 for h in headers)
            or len(set(h.lower() for h in headers)) != len(headers)
        ):
            raise ValueError("CSV needs 1–64 unique, nonempty column headers")
        rows = []
        for index, row in enumerate(reader):
            if index >= 200000:
                raise ValueError("CSV exceeds 200,000 rows")
            if len(row) != len(headers):
                raise ValueError(f"CSV row {index + 2} has a different number of columns")
            rows.append(row)
    except (csv.Error, StopIteration) as exc:
        raise ValueError("Upload a readable CSV with headers and data rows") from exc
    if not rows:
        raise ValueError("CSV contains no data rows")
    preset = "manual mapping"
    if mapping is None:
        match = next(
            (p for p in PRESETS["presets"] if all(c in headers for c in p["required"])), None
        )
        if match:
            mapping = {k: v for k, v in match["mapping"].items() if v in headers}
            odometer_unit = match["odometer_unit"]
            preset = match["id"]
        else:
            return {
                "status": "mapping_required",
                "headers": headers,
                "rows": len(rows),
                "candidate": {},
                "flags": ["Select the columns you can verify against the log"],
                "series": [],
            }
    if (
        not isinstance(mapping, dict)
        or not mapping
        or any(k not in FIELDS or v not in headers for k, v in mapping.items())
        or len(set(mapping.values())) != len(mapping)
    ):
        raise ValueError("Map each known field to one distinct visible column")
    health_label = re.sub(r"[^a-z]", "", mapping.get("soh", "").lower())
    if mapping.get("soh") and (
        CHARGE_LABEL.search(mapping["soh"].replace("_", " "))
        or "charge" in health_label
        or health_label.startswith("soc")
    ):
        raise ValueError("A charge/SOC column cannot be mapped to battery health")
    if odometer_unit not in {None, "mi", "km"}:
        raise ValueError("Select mi or km for the mapped odometer")
    indexes = {k: headers.index(v) for k, v in mapping.items()}
    parsed = [
        {k: row[i] if k == "timestamp" else number(row[i]) for k, i in indexes.items()}
        for row in rows
    ]
    flags, candidate = ["Explicit confirmation required"], {}
    soh = [r.get("soh") for r in parsed]
    invalid_health = any(v is not None and not 0 <= v <= 100 for v in soh)
    if invalid_health:
        flags.append("Reported health contains values outside 0–100; no health value proposed")
    window = []
    if not invalid_health:
        for r in reversed(parsed):
            value = r.get("soh")
            if value is None or len(window) >= SCAN["stable_window_max"]:
                break
            if window and max(window + [value]) - min(window + [value]) > SCAN["stable_spread_pp"]:
                break
            window.append(value)
        if len(window) >= SCAN["stable_window_min"]:
            candidate.update(
                value=median(window),
                measurement="health",
                source="Third-party scan tool log",
                method="BMS capacity estimate",
                stable_rows=len(window),
            )
        elif mapping.get("soh"):
            flags.append(
                "No stable final health window of at least three rows; review the original log"
            )
        else:
            flags.append("No reported battery-health column. Charge level cannot supply health")
    last = parsed[-1]
    if last.get("odometer") is not None:
        if not 0 <= last["odometer"] <= 2000000:
            flags.append("Odometer is outside the supported range")
        elif odometer_unit:
            candidate.update(odometer=last["odometer"], unit=odometer_unit)
        else:
            flags.append("Distance unit not supplied; no odometer proposed")
    if mapping.get("timestamp"):
        stamps = []
        try:
            for r in parsed:
                stamp = datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00"))
                if stamp.tzinfo is None:
                    raise ValueError()
                stamps.append(stamp.astimezone(timezone.utc))
            if any(b < a for a, b in zip(stamps, stamps[1:])):
                raise ValueError()
            candidate["date"] = stamps[-1].date().isoformat()
        except (ValueError, TypeError):
            flags.append(
                "Timestamps need chronological ISO dates with timezone; no reading date proposed"
            )
    else:
        flags.append("Test date absent; enter a verified reading date")
    rests = [
        r
        for r in parsed
        if r.get("current") is not None and abs(r["current"]) <= SCAN["rest_current_a"]
    ]
    for low, high, limit, message in [
        (
            "min_cell_v",
            "max_cell_v",
            SCAN["cell_spread_v"],
            "Cell voltage spread at rest exceeds the illustrative 0.05 V review threshold",
        ),
        (
            "min_temp_c",
            "max_temp_c",
            SCAN["temperature_spread_c"],
            "Battery temperature spread at rest exceeds the illustrative 5°C review threshold",
        ),
    ]:
        if any(
            r.get(low) is not None and r.get(high) is not None and r[high] - r[low] > limit
            for r in rests
        ):
            flags.append(message)
    energy = None
    first = parsed[0]
    if all(r.get(k) is not None for r in parsed for k in ("soc", "charge_kwh")):
        delta = last["soc"] - first["soc"]
        monotone = all(
            b["soc"] >= a["soc"] and b["charge_kwh"] >= a["charge_kwh"]
            for a, b in zip(parsed, parsed[1:])
        )
        if (
            monotone
            and all(0 <= r["soc"] <= 100 for r in parsed)
            and delta >= SCAN["energy_min_soc_change_pp"]
        ):
            e = last["charge_kwh"] - first["charge_kwh"]
            if e > 0:
                energy = {
                    "usable_kwh": round(e / (delta / 100), 2),
                    "soc_change_pp": delta,
                    "basis": "Derived from BMS SOC",
                    "note": "Partial-session extrapolation; SOC and energy measurement error, temperature and charging losses can bias it. Not a capacity SOH reading; no reviewed variant reference is installed.",
                }
    stride = max(1, math.ceil(len(parsed) / 120))
    series = [
        {
            "row": i + 1,
            "soh": r.get("soh") if r.get("soh") is not None and 0 <= r["soh"] <= 100 else None,
            "soc": r.get("soc") if r.get("soc") is not None and 0 <= r["soc"] <= 100 else None,
        }
        for i, r in enumerate(parsed)
        if i % stride == 0 or i == len(parsed) - 1
    ]
    return {
        "status": "review",
        "headers": headers,
        "rows": len(rows),
        "preset": preset,
        "mapping": mapping,
        "odometer_unit": odometer_unit,
        "candidate": candidate,
        "energy": energy,
        "flags": flags,
        "series": series,
        "rule_version": SCAN_VERSION,
        "input_sha256": hashlib.sha256(content).hexdigest(),
    }
