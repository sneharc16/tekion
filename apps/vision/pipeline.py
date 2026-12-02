"""Offline-only inference. Missing local artifacts never trigger a download."""

import hashlib
import importlib.util
import importlib.metadata
import io
import json
import os
from functools import lru_cache
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image, ImageOps
from apps.api.app.ml.fields import extract_fields, VERSION
from apps.api.app.ml.vin import valid

MODEL_DIR = Path(os.getenv("VISION_MODEL_DIR", str(Path(__file__).parent / "models")))
QUALITY = {
    "blur_min": 35.0,
    "glare_max": 0.45,
    "exposure_min": 35,
    "exposure_max": 235,
    "size_min": 400,
}


def provenance(model, version, input_id, artifact=None):
    return {
        "model_id": model,
        "version": version,
        "artifact_sha256": artifact,
        "rule_version": version,
        "provider": "inprocess",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "input_id": input_id,
    }


def validate_image(content):
    if len(content) > 8 * 1024 * 1024:
        raise ValueError("Image must be under 8 MB")
    im = Image.open(io.BytesIO(content))
    if im.format not in ("JPEG", "PNG", "WEBP") or im.width * im.height > 20000000:
        raise ValueError("Upload a PNG, JPEG or WebP under 20 megapixels")
    im.verify()
    return ImageOps.exif_transpose(Image.open(io.BytesIO(content))).convert("RGB")


def ocr_paths():
    # Team-managed manifest contains local filenames and SHA256, never an automatic remote URL.
    lock = MODEL_DIR / "ocr.lock.json"
    if not lock.is_file():
        return None
    data = json.loads(lock.read_text())
    paths = {}
    for task in ("Det", "Cls", "Rec"):
        entry = data[task]
        path = (MODEL_DIR / entry["file"]).resolve()
        if not path.is_relative_to(MODEL_DIR.resolve()) or not path.is_file():
            return None
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            return None
        paths[task] = path
    return paths


def ready():
    return all(
        importlib.util.find_spec(n) for n in ("rapidocr", "onnxruntime", "cv2", "numpy")
    ) and bool(ocr_paths())


def healthz():
    from .scene import artifacts
    from .synthetic import artifact as synthetic_artifact, VERSION as SYNTHETIC_VERSION

    synthetic = synthetic_artifact(MODEL_DIR)

    paths = ocr_paths()
    scene = artifacts(MODEL_DIR)
    from .detectors import artifact

    detectors = {task: artifact(MODEL_DIR, task) for task in ("odometer", "lamps")}
    return {
        "status": "ok",
        "provider": "team-hosted-vision",
        "models": [
            {
                "id": "rapidocr",
                "version": importlib.metadata.version("rapidocr")
                if importlib.util.find_spec("rapidocr")
                else None,
                "status": "active" if ready() else "not_installed",
                "artifacts": {
                    k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in (paths or {}).items()
                },
            },
            {
                "id": "scene",
                "version": SYNTHETIC_VERSION
                if synthetic
                else scene.get("version")
                if scene
                else None,
                "synthetic": bool(synthetic),
                "status": "experimental" if synthetic or scene else "not_installed",
                "artifact_sha256": synthetic[1]
                if synthetic
                else scene["encoder"]["sha256"]
                if scene
                else None,
            },
        ]
        + [
            {
                "id": task,
                "version": SYNTHETIC_VERSION
                if synthetic
                else data.get("version")
                if data
                else None,
                "synthetic": bool(synthetic),
                "status": "experimental" if synthetic or data else "not_installed",
                "artifact_sha256": synthetic[1]
                if synthetic
                else data.get("sha256")
                if data
                else None,
            }
            for task, data in detectors.items()
        ],
        "tasks": {
            "quality": "active" if importlib.util.find_spec("cv2") else "not_installed",
            "ocr": "active" if ready() else "not_installed",
            "scene": "experimental" if synthetic or scene else "model_not_installed",
            **{
                task: "experimental" if synthetic or data else "model_not_installed"
                for task, data in detectors.items()
            },
        },
    }


def quality(im):
    import cv2
    import numpy as np

    resized = im.copy()
    resized.thumbnail((1024, 1024))
    rgb = np.array(resized)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    metrics = {
        "blur": float(cv2.Laplacian(gray, cv2.CV_64F).var()),
        "glare": float((cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[:, :, 2] > 250).mean()),
        "exposure": float(gray.mean()),
        "size": min(im.size),
    }
    messages = []
    if metrics["blur"] < QUALITY["blur_min"]:
        messages.append("The photo may be blurred. Hold the phone steady and retake.")
    if metrics["glare"] > QUALITY["glare_max"]:
        messages.append("Bright areas may hide text. Check the image for glare.")
    if not QUALITY["exposure_min"] <= metrics["exposure"] <= QUALITY["exposure_max"]:
        messages.append("Lighting may hide text. Try even lighting.")
    if metrics["size"] < QUALITY["size_min"]:
        messages.append("The photo is small. Move closer to the screen.")
    return {
        "ok": not messages,
        "metrics": metrics,
        "messages": messages,
        "thresholds": QUALITY,
        "calibration": "Illustrative thresholds; inspect evaluation before relying on this hint",
    }


@lru_cache(maxsize=1)
def ocr_engine():
    from rapidocr import RapidOCR
    from rapidocr.utils.download_file import DownloadFile

    def no_download(*args, **kwargs):
        raise RuntimeError("Runtime model/font downloads are disabled")

    DownloadFile.run = no_download
    fonts = [
        os.getenv("VISION_FONT_PATH", ""),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    font = next((p for p in fonts if p and Path(p).is_file()), None)
    if not font:
        raise ValueError(
            "Install a local font or set VISION_FONT_PATH; runtime downloads are disabled"
        )
    return RapidOCR(
        params={
            **{f"{k}.model_path": str(v) for k, v in ocr_paths().items()},
            "Global.font_path": font,
            "Global.log_level": "warning",
            "EngineConfig.onnxruntime.intra_op_num_threads": 2,
            "EngineConfig.onnxruntime.inter_op_num_threads": 2,
        }
    )


def analyze_bytes(content, tasks=None):
    im = validate_image(content)
    input_id = hashlib.sha256(content).hexdigest()
    tasks = set(tasks or ["quality", "scene", "ocr", "fields", "vin", "odometer", "lamps"])
    result = {
        "status": "review",
        "provider": "inprocess",
        "image": {"width": im.width, "height": im.height},
        "ocr": [],
        "provenance": provenance("voltlens", VERSION, input_id),
    }
    for name in tasks:
        if name in ("scene", "odometer", "lamps"):
            result[name] = {
                "status": "model_not_installed",
                "provenance": provenance(name, "not-installed", input_id),
            }
    if "scene" in tasks:
        from .scene import classify

        from .synthetic import artifact as synthetic_artifact, scene as synthetic_scene

        scene = (
            synthetic_scene(im, MODEL_DIR)
            if synthetic_artifact(MODEL_DIR)
            else classify(im, MODEL_DIR)
        )
        scene["provenance"] = provenance(
            scene.get("model_id", "scene"),
            scene.get("version", "not-installed"),
            input_id,
            scene.get("artifact_sha256"),
        )
        result["scene"] = scene
    if "quality" in tasks:
        result["quality"] = (
            dict(quality(im), provenance=provenance("quality-gate", "quality-v1", input_id))
            if importlib.util.find_spec("cv2")
            else {"status": "unavailable", "messages": []}
        )
    if tasks & {"ocr", "fields", "vin"} and ready():
        import numpy as np

        paths = ocr_paths()
        engine = ocr_engine()
        output = engine(np.array(im)[:, :, ::-1])
        # RapidOCROutput, verified against the pinned installed package.
        if output.boxes is not None:
            for quad, text, score in zip(output.boxes, output.txts, output.scores):
                quad = [[float(x), float(y)] for x, y in quad]
                xs = [p[0] for p in quad]
                ys = [p[1] for p in quad]
                result["ocr"].append(
                    {
                        "text": str(text),
                        "score": float(score),
                        "quad": quad,
                        "bbox": [
                            max(0, min(1, min(xs) / im.width)),
                            max(0, min(1, min(ys) / im.height)),
                            max(0, min(1, max(xs) / im.width)),
                            max(0, min(1, max(ys) / im.height)),
                        ],
                    }
                )
        result["ocr_provenance"] = provenance(
            "rapidocr",
            importlib.metadata.version("rapidocr"),
            input_id,
            hashlib.sha256(
                json.dumps(
                    {k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in paths.items()},
                    sort_keys=True,
                ).encode()
            ).hexdigest(),
        )
    else:
        result["status"] = "unavailable"
    result.update(extract_fields(result["ocr"]))
    if result["status"] == "unavailable":
        result["candidate"].update(
            status="unavailable",
            message="OCR models are not installed. Review the image and enter a confirmed reading manually.",
        )
    if "vin" in tasks:
        found = []
        if importlib.util.find_spec("zxingcpp"):
            import zxingcpp

            found = [
                x.text.upper().strip()
                for x in zxingcpp.read_barcodes(im)
                if valid(x.text.upper().strip())
            ]
        fallback = result["candidate"].get("detected_vin")
        if not found and fallback and valid(fallback):
            found = [fallback]
        result["vin"] = {
            "values": sorted(set(found)),
            "status": "review" if found else "not_found",
            "provenance": provenance("vin-check", "vin-check-v1", input_id),
        }
        if len(set(found)) == 1:
            result["candidate"]["detected_vin"] = found[0]
    for task in tasks & {"odometer", "lamps"}:
        from .detectors import detect

        try:
            from .synthetic import artifact as synthetic_artifact, detect as synthetic_detect

            detector = synthetic_detect if synthetic_artifact(MODEL_DIR) else detect
            result[task] = detector(im, MODEL_DIR, task, ocr_engine() if ready() else None)
        except (ValueError, ImportError, OSError, RuntimeError):
            result[task] = {"status": "unavailable", "detections": []}
    return result
