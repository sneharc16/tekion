"""Team-owned inference with explicit offline behavior and conservative field rules."""

import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
import httpx
from pydantic import BaseModel, Field, ConfigDict
from ..ml.fields import extract_fields, VERSION
from ..ml.signing import signature
from ..ml.cluster import validated_task
from ..ml.vin import valid as valid_vin
from . import extraction


class OCRItem(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    text: str = Field(max_length=2000)
    score: float | None = Field(default=None, ge=0, le=1)
    bbox: list[float] | None = Field(default=None, min_length=4, max_length=4)


def timeout():
    try:
        return max(1, min(60, float(os.getenv("VISION_TIMEOUT_S", "20"))))
    except ValueError:
        return 20


def inprocess_ready():
    try:
        from apps.vision.pipeline import ready

        return ready()
    except (ImportError, OSError, ValueError, KeyError):
        return False


def configured():
    choice = os.getenv("VISION_PROVIDER", "auto")
    states = {
        "native": extraction.NATIVE.is_file(),
        "tesseract": bool(os.getenv("TESSERACT_BIN", "").strip()),
        "service": os.getenv("DATA_MODE", "fixture") == "live"
        and bool(os.getenv("VISION_SERVICE_URL"))
        and len(os.getenv("VISION_SERVICE_SECRET", "")) >= 32,
    }
    if choice in ("auto", "inprocess"):
        states["inprocess"] = inprocess_ready()
    return any(states.values()) if choice == "auto" else states.get(choice, False)


def service(path, client=None):
    url = os.getenv("VISION_SERVICE_URL", "").rstrip("/")
    secret = os.getenv("VISION_SERVICE_SECRET", "")
    if os.getenv("DATA_MODE", "fixture") != "live":
        raise ValueError("Fixture mode: remote vision disabled")
    if not url or len(secret) < 32:
        raise ValueError("Team service URL/signing secret not configured")
    if client is None:
        with httpx.Client(timeout=timeout(), follow_redirects=False) as owned:
            return service(path, owned)
    request = client.build_request(
        "POST",
        url + "/v1/analyze",
        files={"image": ("evidence.jpg", path.read_bytes(), "image/jpeg")},
        data={
            "options": json.dumps(
                {"tasks": ["quality", "scene", "ocr", "fields", "vin", "odometer", "lamps"]}
            )
        },
    )
    body = request.read()
    stamp = str(int(time.time()))
    request.headers["X-VV-Timestamp"] = stamp
    request.headers["X-VV-Signature"] = signature(secret, stamp, body)
    response = client.send(request)
    response.raise_for_status()
    if len(response.content) > 1024 * 1024:
        raise ValueError("Vision response too large")
    return response.json()


def inprocess(path, tasks=None):
    if not inprocess_ready():
        raise ValueError("Local ONNX dependencies or pinned models not installed")
    completed = subprocess.run(
        [sys.executable, "-m", "apps.vision.worker"],
        input=json.dumps({"path": str(path.resolve()), "tasks": tasks}),
        capture_output=True,
        text=True,
        timeout=timeout(),
        check=True,
        cwd=Path(__file__).resolve().parents[4],
    )
    return json.loads(completed.stdout)


def local_text(path, provider):
    binary = (
        str(extraction.NATIVE) if provider == "native" else os.getenv("TESSERACT_BIN", "").strip()
    )
    if not binary or (provider == "native" and not extraction.NATIVE.is_file()):
        raise ValueError("Local provider not installed")
    command = (
        [binary, "image", str(path)] if provider == "native" else [binary, str(path), "stdout"]
    )
    r = subprocess.run(command, capture_output=True, text=True, timeout=timeout(), check=True)
    data = json.loads(r.stdout) if provider == "native" else {"text": r.stdout}
    return {
        "ocr": [
            {"text": line, "score": data.get("confidence"), "bbox": None}
            for line in data["text"][:10000].splitlines()
        ],
        "scene": {"status": "model_not_installed"},
        "quality": {
            "status": "unavailable",
            "messages": ["This provider has no image quality analysis. Check the original image."],
        },
    }


def normalize(raw, provider, input_id, attempts):
    if not isinstance(raw, dict) or not isinstance(raw.get("ocr"), list) or len(raw["ocr"]) > 1000:
        raise ValueError("Invalid vision response")
    items = []
    for item in raw["ocr"]:
        value = OCRItem.model_validate(item).model_dump()
        b = value["bbox"]
        if b and (not all(0 <= x <= 1 for x in b) or b[0] > b[2] or b[1] > b[3]):
            raise ValueError("Invalid OCR geometry")
        items.append(value)
    fields = extract_fields(items)
    quality = raw.get("quality", {"status": "unavailable", "messages": []})
    scene = raw.get("scene", {"status": "model_not_installed"})
    if not isinstance(quality, dict) or not isinstance(scene, dict):
        raise ValueError("Invalid analysis context")
    if not isinstance(quality.get("messages", []), list) or any(
        not isinstance(m, str) or len(m) > 1000 for m in quality.get("messages", [])
    ):
        raise ValueError("Invalid quality messages")
    if scene.get("label") is not None and scene["label"] not in {
        "diagnostic_screen",
        "instrument_cluster",
        "charge_screen",
        "printed_report",
        "vin_label",
        "underbody",
        "other",
    }:
        raise ValueError("Invalid scene label")
    vin = raw.get("vin", {"status": "unavailable"})
    if not isinstance(vin, dict) or not isinstance(vin.get("values", []), list):
        raise ValueError("Invalid VIN result")
    found = {v for v in vin.get("values", []) if valid_vin(v)}
    detected = fields["candidate"]["detected_vin"]
    if detected and valid_vin(detected):
        found.add(detected)
    if len(found) == 1:
        fields["candidate"]["detected_vin"] = next(iter(found))
    elif len(found) > 1:
        fields["candidate"]["review_flags"].append("Multiple VINs found; verify vehicle identity")
    # Trust no service-supplied legacy candidate or instruction. Recompute shared rules.
    return {
        "status": "review",
        "provider": provider,
        "ocr": items,
        **fields,
        "quality": quality,
        "scene": scene,
        "vin": vin,
        "odometer": validated_task(raw.get("odometer", {"status": "model_not_installed"})),
        "lamps": validated_task(raw.get("lamps", {"status": "model_not_installed"})),
        "attempts": attempts,
        "provenance": {
            "model_id": "voltlens-fields",
            "version": VERSION,
            "rule_version": VERSION,
            "provider": provider,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "input_id": input_id,
            "artifact_sha256": hashlib.sha256(
                Path(__file__).parents[1].joinpath("ml/fields.py").read_bytes()
            ).hexdigest(),
        },
        "provider_provenance": raw.get("ocr_provenance"),
    }


def analyze(path, input_id=None, client=None):
    path = Path(path)
    input_id = input_id or hashlib.sha256(path.read_bytes()).hexdigest()
    choice = os.getenv("VISION_PROVIDER", "auto")
    providers = ["service", "inprocess", "native", "tesseract"] if choice == "auto" else [choice]
    attempts = []
    for provider in providers:
        try:
            if provider == "service":
                raw = service(path, client)
            elif provider == "inprocess":
                raw = inprocess(path)
            elif provider in ("native", "tesseract"):
                raw = local_text(path, provider)
            else:
                raise ValueError("Automatic analysis disabled or provider unknown")
            if raw.get("status") in ("unavailable", "failed"):
                raise ValueError("Provider could not analyze the image")
            return normalize(raw, provider, input_id, attempts)
        except (
            ValueError,
            TypeError,
            KeyError,
            OSError,
            httpx.HTTPError,
            subprocess.SubprocessError,
        ):
            # Do not surface provider URLs, secrets or raw process stderr.
            attempts.append(
                {
                    "provider": provider,
                    "reason": "Disabled, unavailable, timed out or invalid response",
                }
            )
    result = normalize({"ocr": []}, "none", input_id, attempts)
    result["status"] = "unavailable"
    result["candidate"].update(
        status="unavailable",
        message="Automatic analysis is unavailable. The image is saved; enter a confirmed reading manually.",
    )
    return result
