"""Review signals, not fraud findings. No exclusion or confirmation side effects."""

import os
from datetime import date, datetime, timezone
from PIL import Image, ImageOps

VERSION = "image-integrity-v1"


def fingerprints(image):
    image = ImageOps.exif_transpose(image).convert("L")
    small = list(image.resize((9, 8), Image.Resampling.LANCZOS).getdata())
    dhash = sum(
        int(small[y * 9 + x] > small[y * 9 + x + 1]) << (y * 8 + x)
        for y in range(8)
        for x in range(8)
    )
    square = list(image.resize((8, 8), Image.Resampling.LANCZOS).getdata())
    mean = sum(square) / 64
    ahash = sum(int(value > mean) << i for i, value in enumerate(square))
    return {"dhash": f"{dhash:016x}", "ahash": f"{ahash:016x}"}


def capture_time(image):
    """Read one camera timestamp only. Never retain GPS, serials or maker notes."""
    try:
        exif = image.getexif()
        text = exif.get_ifd(0x8769).get(36867) or exif.get(36867)
        if not text:
            return None
        return datetime.strptime(str(text), "%Y:%m:%d %H:%M:%S").isoformat()
    except (TypeError, ValueError, KeyError, AttributeError, OSError):
        return None


def distance(left, right):
    if (
        not isinstance(left, str)
        or not isinstance(right, str)
        or len(left) != 16
        or len(right) != 16
    ):
        return None
    try:
        return (int(left, 16) ^ int(right, 16)).bit_count()
    except ValueError:
        return None


def threshold():
    try:
        return max(0, min(64, int(os.getenv("IMAGE_MATCH_MAX_DISTANCE", "6"))))
    except ValueError:
        return 6


def review(attachment, draft, evidence, attachments, vehicles, input_id):
    flags, seen = [], set()
    for item in evidence:
        other = attachments.get(item.get("attachment"))
        if not other or item.get("id") == draft.get("id"):
            continue
        gap = distance(attachment.get("dhash"), other.get("dhash"))
        if gap is None or gap > threshold():
            continue
        key = (item["vehicle"], item["date"])
        if key in seen or (item["vehicle"] == draft["vehicle"] and item["date"] == draft["date"]):
            continue
        seen.add(key)
        cross = item["vehicle"] != draft["vehicle"]
        stock = vehicles.get(item["vehicle"], {}).get("stock", "another vehicle")
        flags.append(
            {
                "code": "cross_vehicle_image" if cross else "prior_date_image",
                "message": f"This image closely matches evidence attached to {stock} on {item['date']}"
                if cross
                else f"This image closely matches evidence from {item['date']}",
                "distance": gap,
                "reference_attachment": other["id"],
                "reference_vehicle": item["vehicle"],
                "reference_date": item["date"],
            }
        )
    captured = attachment.get("captured_at")
    if captured:
        try:
            delta = (
                date.fromisoformat(draft["date"]) - datetime.fromisoformat(captured).date()
            ).days
            if delta > 1:
                flags.append(
                    {"code": "photo_predates", "message": "Photo predates the stated test date"}
                )
            if delta < -30:
                flags.append(
                    {
                        "code": "photo_after",
                        "message": "Photo was taken more than 30 days after the stated test date",
                    }
                )
        except ValueError:
            pass
    return {
        "flags": flags,
        "capture_time_note": "Camera local time; timezone not verified"
        if captured
        else "No camera capture time available",
        "provenance": {
            "model_id": "dhash-integrity",
            "version": VERSION,
            "rule_version": VERSION,
            "provider": "Pillow/local-rules",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "input_id": input_id,
            "max_hamming_distance": threshold(),
        },
    }
