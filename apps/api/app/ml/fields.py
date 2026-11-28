"""Conservative geometric field proposals. OCR is data, never an instruction."""

import re
from datetime import datetime

VERSION = "fields-v1"
LEXICONS = {
    "health": ("state of health", "SOH", "battery health"),
    "charge": ("state of charge", "SOC", "charge level", "battery level", "charging", "charge"),
    "odometer": ("odometer", "mileage", "ODO", "total distance"),
    "date": ("test date", "report date", "date"),
    "vin": ("VIN",),
}
LABEL = re.compile(
    r"\b(?:"
    + "|".join(r"\s*".join(re.escape(w) for w in s.split()) for vs in LEXICONS.values() for s in vs)
    + r")\b",
    re.I,
)
PERCENT = re.compile(r"(?<![\d.-])(-?\d{1,4}(?:\.\d+)?)\s*%")
DISTANCE = re.compile(
    r"(?<!\d)(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?\s*(kilometers|miles|km|mi)?\b", re.I
)


def parse_date(text):
    patterns = [
        (r"\b\d{4}-\d{2}-\d{2}\b", "%Y-%m-%d"),
        (r"\b[A-Za-z]{3} \d{1,2}, \d{4}\b", "%b %d, %Y"),
        (r"\b\d{1,2} [A-Za-z]{3} \d{4}\b", "%d %b %Y"),
    ]
    for pattern, fmt in patterns:
        m = re.search(pattern, text)
        if m:
            try:
                return datetime.strptime(m[0], fmt).date().isoformat(), None
            except ValueError:
                return None, "Date is not valid"
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", text)
    if m:
        a, b, year = map(int, m.groups())
        if a <= 12 and b <= 12:
            return None, "Date format is ambiguous"
        try:
            return datetime(year, b if a > 12 else a, a if a > 12 else b).date().isoformat(), None
        except ValueError:
            return None, "Date is not valid"
    return None, None


def _value(name, text):
    if name in ("health", "charge"):
        m = PERCENT.search(text)
        if m:
            value = float(m[1])
            return (
                (value, "%", None)
                if 0 <= value <= 100
                else (None, None, "Percentage is outside 0–100")
            )
    elif name == "odometer":
        m = DISTANCE.search(text)
        if m:
            if not m[3]:
                return None, None, "Distance unit not visible"
            return (
                float(m[1].replace(",", "") + ("." + m[2] if m[2] else "")),
                "km" if m[3].lower().startswith("k") else "mi",
                None,
            )
    elif name == "date":
        value, flag = parse_date(text)
        return value, None, flag
    elif name == "vin":
        m = re.search(r"\b[A-HJ-NPR-Z0-9]{17}\b", text, re.I)
        if m:
            return m[0].upper(), None, None
    return None, None, None


def _kind(label):
    return next(
        k
        for k, vs in LEXICONS.items()
        if re.sub(r"\s+", "", label.casefold()) in [v.replace(" ", "").casefold() for v in vs]
    )


def extract_fields(items, transcript=None):
    """Normalized boxes [x0,y0,x1,y1]; missing boxes stay absent, never invented."""
    fields, flags = [], ["Explicit confirmation required"]
    transcript = transcript if transcript is not None else "\n".join(i["text"] for i in items)
    for index, item in enumerate(items):
        labels = list(LABEL.finditer(item["text"]))
        for li, label in enumerate(labels):
            name = _kind(label[0])
            end = labels[li + 1].start() if li + 1 < len(labels) else len(item["text"])
            own = item["text"][label.end() : end]
            value, unit, flag = _value(name, own)
            candidate, factor, rule = item, 1.0, "same_item"
            if value is None and not flag and not own.strip(" :=/-"):
                options = []
                box = item.get("bbox")
                for j, other in enumerate(items):
                    if j == index or LABEL.search(other["text"]):
                        continue  # Never borrow a value owned by another label.
                    ob = other.get("bbox")
                    if box and ob:
                        height = max(0.001, box[3] - box[1])
                        if (
                            ob[0] >= box[2]
                            and abs((ob[1] + ob[3] - box[1] - box[3]) / 2) <= 0.6 * height
                        ):
                            options.append((0, ob[0] - box[2], other, 0.9, "right"))
                        overlap = max(0, min(box[2], ob[2]) - max(box[0], ob[0]))
                        if 0 <= ob[1] - box[3] <= 1.5 * height and overlap >= 0.3 * max(
                            0.001, min(box[2] - box[0], ob[2] - ob[0])
                        ):
                            options.append((1, ob[1] - box[3], other, 0.8, "below"))
                    elif not box and not ob and j == index + 1:
                        options.append((2, 0, other, 0.8, "next_text_line"))
                # Only the nearest candidate is considered, not a distant unrelated value.
                if options:
                    _, _, candidate, factor, rule = min(options, key=lambda x: x[:2])
                    value, unit, flag = _value(name, candidate["text"])
            if flag:
                flags.append(flag)
            if value is not None:
                scores = [x.get("score") for x in (item, candidate)]
                confidence = (
                    round(min(scores) * factor, 4) if all(s is not None for s in scores) else None
                )
                fields.append(
                    {
                        "name": name,
                        "value": value,
                        "unit": unit,
                        "bbox": candidate.get("bbox"),
                        "confidence": confidence,
                        "source_text": item["text"]
                        if candidate is item
                        else item["text"] + " → " + candidate["text"],
                        "rule": VERSION + ":" + rule,
                        "_value_item": id(candidate),
                        "_paired": candidate is not item,
                    }
                )
    # A geometric value owned by a charge label cannot also supply health.
    charge_items = {f["_value_item"] for f in fields if f["name"] == "charge"}
    fields = [
        f
        for f in fields
        if not (f["name"] == "health" and f["_paired"] and f["_value_item"] in charge_items)
    ]
    for field in fields:
        field.pop("_value_item")
        field.pop("_paired")
    values = {f["value"] for f in fields if f["name"] == "health"}
    if len(values) > 1:
        flags.append("Multiple health values found")
    health = len(values) == 1
    if not health:
        flags.append("Health measurement could not be identified")
    if any(f["confidence"] is not None and f["confidence"] < 0.8 for f in fields):
        flags.append("OCR confidence is low; inspect the original image")

    def unique(name):
        rows = [f for f in fields if f["name"] == name]
        return rows[0] if len({(f["value"], f["unit"]) for f in rows}) == 1 else {}

    odo, dt, vin = unique("odometer"), unique("date"), unique("vin")
    legacy = {
        "status": "review",
        "transcript": transcript[:10000],
        "measurement": "health" if health else "ambiguous",
        "value": next(iter(values)) if health else None,
        "date": dt.get("value"),
        "odometer": odo.get("value"),
        "unit": odo.get("unit"),
        "detected_vin": vin.get("value"),
        "review_flags": list(dict.fromkeys(flags)),
        "message": "Review extracted fields against the original image. Nothing is confirmed yet."
        if health
        else "We could not confirm this is battery health. Select the measurement type or enter a confirmed health reading.",
        "confidence": "review required",
    }
    return {"fields": fields, "candidate": legacy}


def text_candidates(transcript, confidence=None):
    return extract_fields(
        [{"text": s, "score": confidence, "bbox": None} for s in transcript[:10000].splitlines()],
        transcript,
    )["candidate"]
