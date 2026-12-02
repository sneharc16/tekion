"""Opt-in synthetic-trained CPU prototype. No real-photo validation or runtime downloads."""

import hashlib
import json
import os
from pathlib import Path
from functools import lru_cache

VERSION = "synthetic-cpu-v1"
NOTICE = "Synthetic-trained prototype; real-photo accuracy has not been evaluated."


@lru_cache(maxsize=4)
def _decode(content):
    model = json.loads(content)
    if model.get("version") != VERSION or model.get("training") != "synthetic":
        return None
    classes = {
        "scene": [
            "diagnostic_screen",
            "instrument_cluster",
            "charge_screen",
            "printed_report",
            "vin_label",
            "underbody",
            "other",
        ],
        "lamps": ["master_warning", "charging_system_issue", "low_tire_pressure", "background"],
        "odometer": ["odometer", "background"],
    }
    for task, expected in classes.items():
        head = model["heads"][task]
        if head["classes"] != expected or len(head["weights"]) != (769 if task == "scene" else 402):
            return None
        if any(len(row) != len(expected) for row in head["weights"]):
            return None
    return model


def artifact(directory):
    if os.getenv("VISION_SYNTHETIC_MODELS", "false").lower() != "true":
        return None
    directory = Path(directory).resolve()
    path = directory / "synthetic.lock.json"
    try:
        if path.stat().st_size > 10000:
            return None
        manifest = json.loads(path.read_text())
        file = (directory / manifest["file"]).resolve()
        if not file.is_relative_to(directory) or file.stat().st_size > 2000000:
            return None
        content = file.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        if digest != manifest["sha256"]:
            return None
        model = _decode(content)
        return (model, digest) if model else None
    except (OSError, ValueError, TypeError, KeyError):
        return None


def features(image, task):
    import cv2
    import numpy as np

    rgb = np.array(image.convert("RGB"))
    if task == "scene":
        small = cv2.resize(rgb, (16, 12), interpolation=cv2.INTER_AREA) / 255
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        edges = cv2.resize(cv2.Canny(gray, 60, 140), (16, 12), interpolation=cv2.INTER_AREA) / 255
        return np.concatenate([small.ravel(), edges.ravel(), [1.0]])
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    small = cv2.resize(gray, (20, 20), interpolation=cv2.INTER_AREA) / 255
    # Normalize illumination while retaining spatial shape and aspect ratio.
    small = (small - small.mean()) / max(float(small.std()), 0.08)
    return np.concatenate([small.ravel(), [image.width / max(image.height, 1), 1.0]])


def classify_crop(image, task, model):
    import numpy as np

    head = model["heads"][task]
    scores = features(image, task) @ np.asarray(head["weights"])
    if not np.isfinite(scores).all():
        raise ValueError("Invalid prototype classifier output")
    index = int(scores.argmax())
    # Softmax score is for ranking only, not calibrated accuracy/confidence.
    probabilities = np.exp(np.clip(scores - scores.max(), -60, 0))
    probabilities /= probabilities.sum()
    return head["classes"][index], float(probabilities[index])


def regions(image, task):
    import cv2
    import numpy as np

    rgb = np.array(image.convert("RGB"))
    h, w = rgb.shape[:2]
    if task == "lamps":
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        mask = ((hsv[:, :, 1] > 100) & (hsv[:, :, 2] > 95)).astype("uint8") * 255
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((9, 9), dtype="uint8"))
    else:
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        mask = (gray > 140).astype("uint8") * 255
        if (mask > 0).mean() > 0.45:
            return []
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), dtype="uint8"))
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    result = []
    for contour in contours:
        x, y, bw, bh = cv2.boundingRect(contour)
        if task == "lamps":
            if not (20 <= bw <= w * 0.18 and 15 <= bh <= h * 0.22 and 0.5 <= bw / bh <= 2):
                continue
            pad = round(max(bw, bh) * 0.18)
        else:
            if not (bw >= 100 and bh >= 30 and 2.2 <= bw / bh <= 7 and bw < w * 0.7):
                continue
            pad = 0
        result.append(
            [max(0, x - pad), max(0, y - pad), min(w, x + bw + pad), min(h, y + bh + pad)]
        )
    return sorted(result)[:50]


def scene(image, directory):
    found = artifact(directory)
    if not found:
        return {"status": "model_not_installed"}
    model, sha = found
    label, score = classify_crop(image, "scene", model)
    return {
        "status": "hint",
        "label": label,
        "score": score,
        "message": NOTICE
        + (
            " Charging screens show charge, not battery health."
            if label == "charge_screen"
            else " Scene does not establish measurement type."
        ),
        "model_id": "synthetic-scene-ridge",
        "version": VERSION,
        "artifact_sha256": sha,
        "synthetic": True,
    }


def detect(image, directory, task, ocr=None):
    found = artifact(directory)
    if not found:
        return {"status": "model_not_installed", "detections": []}
    from .pipeline import provenance

    model, sha = found
    result = {
        "status": "not_found",
        "detections": [],
        "synthetic": True,
        "message": NOTICE,
        "provenance": provenance(
            "synthetic-" + task + "-ridge",
            VERSION,
            hashlib.sha256(image.tobytes()).hexdigest(),
            sha,
        ),
    }
    for b in regions(image, task):
        label, score = classify_crop(image.crop(b), task, model)
        if label == "background":
            continue
        result["detections"].append(
            {
                "label": label,
                "score": score,
                "bbox": [
                    b[0] / image.width,
                    b[1] / image.height,
                    b[2] / image.width,
                    b[3] / image.height,
                ],
            }
        )
    if result["detections"]:
        result["status"] = "review"
    if task == "odometer" and len(result["detections"]) == 1 and ocr:
        import re
        import numpy as np

        b = result["detections"][0]["bbox"]
        crop = image.crop(
            [
                round(v * s)
                for v, s in zip(b, [image.width, image.height, image.width, image.height])
            ]
        )
        output = ocr(np.array(crop)[:, :, ::-1])
        text = " ".join(output.txts or [])
        numbers = re.findall(r"(?<![\d.])\d[\d,]*(?:\.\d+)?", text)
        if len(numbers) == 1:
            result["value"] = float(numbers[0].replace(",", ""))
            result["unit"] = (
                "km"
                if re.search(r"\bkm\b", text, re.I)
                else "mi"
                if re.search(r"\b(mi|miles)\b", text, re.I)
                else None
            )
    return result
