"""Optional pinned OpenCLIP image encoder; labels are hints, never measurements."""

import hashlib
import json
from pathlib import Path

LABELS = (
    "diagnostic_screen",
    "instrument_cluster",
    "charge_screen",
    "printed_report",
    "vin_label",
    "underbody",
    "other",
)


def artifacts(directory):
    directory = Path(directory).resolve()
    manifest = directory / "scene.lock.json"
    if not manifest.is_file():
        return None
    data = json.loads(manifest.read_text())
    for key in ("encoder", "text"):
        path = (directory / data[key]["file"]).resolve()
        if not path.is_relative_to(directory) or not path.is_file():
            return None
        if hashlib.sha256(path.read_bytes()).hexdigest() != data[key]["sha256"]:
            return None
    return data


def classify(image, directory):
    data = artifacts(directory)
    if not data:
        return {"status": "model_not_installed"}
    import numpy as np
    import onnxruntime as ort
    from PIL import ImageOps, Image

    directory = Path(directory)
    table = json.loads((directory / data["text"]["file"]).read_text())
    if tuple(table["labels"]) != LABELS:
        raise ValueError("Unexpected scene taxonomy")
    # Export script checks this exact preprocessing against the original transform.
    pixels = (
        np.asarray(
            ImageOps.fit(image.convert("RGB"), (224, 224), Image.Resampling.BICUBIC),
            dtype=np.float32,
        )
        / 255
    )
    pixels = (pixels - np.array(data["mean"], dtype=np.float32)) / np.array(
        data["std"], dtype=np.float32
    )
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(
        str(directory / data["encoder"]["file"]),
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    vector = session.run(None, {"image": pixels.transpose(2, 0, 1)[None]})[0][0]
    vector /= max(float(np.linalg.norm(vector)), 1e-12)
    scores = np.array(table["embeddings"], dtype=np.float32) @ vector
    if not np.isfinite(scores).all():
        raise ValueError("Invalid scene scores")
    index = int(scores.argmax())
    label = LABELS[index]
    return {
        "status": "hint",
        "label": label,
        "similarities": {name: float(score) for name, score in zip(LABELS, scores)},
        "message": "This looks like a charging screen. Charging screens show charge, not battery health."
        if label == "charge_screen"
        else "Scene is a suggestion. Check the source against the image.",
        "model_id": data["model_id"],
        "version": data["version"],
        "artifact_sha256": data["encoder"]["sha256"],
    }
