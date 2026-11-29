"""Optional RF-DETR Nano/Small ONNX inference; no runtime downloads or training imports."""

import hashlib
import json
from pathlib import Path
from apps.api.app.ml.cluster import EV_LAMPS, LAMPS


def artifact(directory, task):
    directory = Path(directory).resolve()
    manifest = directory / f"{task}.lock.json"
    if not manifest.is_file():
        return None
    try:
        data = json.loads(manifest.read_text())
        if data["variant"] not in {"nano", "small"} or data["license"] != "Apache-2.0":
            return None
        path = (directory / data["file"]).resolve()
        if not path.is_relative_to(directory) or not path.is_file():
            return None
        if hashlib.sha256(path.read_bytes()).hexdigest() != data["sha256"]:
            return None
        # Only the contiguous zero-based custom COCO layout is accepted.
        if data.get("background_slot") != -1 or not data.get("classes"):
            return None
        if task == "odometer" and data["classes"] != ["odometer"]:
            return None
        if task == "lamps" and any(c not in LAMPS for c in data["classes"]):
            return None
        return data
    except (ValueError, KeyError, TypeError, OSError):
        return None


def enabled(label, data):
    if label not in EV_LAMPS:
        return True
    gate = data.get("evaluation", {}).get(label, {})
    return (
        gate.get("labelled_images", 0) >= 60
        and gate.get("heldout_images", 0) > 0
        and isinstance(gate.get("recall"), (float, int))
        and 0 < gate["recall"] <= 1
        and bool(gate.get("eval_sha256"))
    )


def decode(boxes, logits, data):
    import numpy as np

    boxes, logits = np.asarray(boxes), np.asarray(logits)
    if (
        boxes.ndim != 2
        or boxes.shape[1] != 4
        or logits.shape != (len(boxes), len(data["classes"]) + 1)
    ):
        raise ValueError("Detector export does not match the reviewed class layout")
    if not np.isfinite(boxes).all() or not np.isfinite(logits).all():
        raise ValueError("Nonfinite detector output")
    scores = 1 / (1 + np.exp(-np.clip(logits[:, :-1], -88, 88)))
    result = []
    for box, score in zip(boxes, scores):
        label_index = int(score.argmax())
        label = data["classes"][label_index]
        if score[label_index] < data.get("threshold", 0.5) or not enabled(label, data):
            continue
        cx, cy, w, h = box
        bbox = [max(0, min(1, float(x))) for x in [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]]
        if bbox[0] >= bbox[2] or bbox[1] >= bbox[3]:
            continue
        result.append({"label": label, "score": float(score[label_index]), "bbox": bbox})
    return sorted(result, key=lambda x: -x["score"])[:100]


def detect(image, directory, task, ocr=None):
    data = artifact(directory, task)
    if data is None:
        return {"status": "model_not_installed", "detections": []}
    import numpy as np
    import cv2
    import onnxruntime as ort
    from .pipeline import provenance

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(
        str(Path(directory) / data["file"]),
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    inp = session.get_inputs()[0]
    height, width = inp.shape[2:4]
    if not isinstance(height, int) or not isinstance(width, int) or max(height, width) > 2048:
        raise ValueError("Detector requires bounded fixed input dimensions")
    # Bilinear float resize without antialiasing matches the documented tensor preprocessing.
    pixels = cv2.resize(
        np.array(image.convert("RGB"), dtype=np.float32) / 255,
        (width, height),
        interpolation=cv2.INTER_LINEAR,
    )
    pixels = (pixels - np.array([0.485, 0.456, 0.406], dtype=np.float32)) / np.array(
        [0.229, 0.224, 0.225], dtype=np.float32
    )
    outputs = dict(
        zip(
            [o.name for o in session.get_outputs()],
            session.run(None, {inp.name: pixels.transpose(2, 0, 1)[None]}),
        )
    )
    # Never infer outputs by tensor shape: three classes collide with the four box coordinates.
    if "dets" not in outputs or "labels" not in outputs:
        raise ValueError("Export requires named dets/labels outputs")
    rows = decode(outputs["dets"][0], outputs["labels"][0], data)
    result = {
        "status": "review" if rows else "not_found",
        "detections": rows,
        "provenance": provenance(
            "rfdetr-" + task,
            data["version"],
            hashlib.sha256(image.tobytes()).hexdigest(),
            data["sha256"],
        ),
    }
    if task == "odometer" and len(rows) == 1 and ocr:
        import re

        b = rows[0]["bbox"]
        crop = image.crop(
            (
                round(b[0] * image.width),
                round(b[1] * image.height),
                round(b[2] * image.width),
                round(b[3] * image.height),
            )
        )
        output = ocr(np.array(crop)[:, :, ::-1])
        text = " ".join(output.txts or [])
        # Crop alone does not establish a unit. Preserve unknown rather than assuming miles.
        matches = re.findall(r"(?<![\d.])\d[\d,]*(?:\.\d+)?", text)
        if len(matches) == 1:
            result["value"] = float(matches[0].replace(",", ""))
            result["unit"] = (
                "km"
                if re.search(r"\bkm\b", text, re.I)
                else "mi"
                if re.search(r"\b(mi|miles)\b", text, re.I)
                else None
            )
    return result
