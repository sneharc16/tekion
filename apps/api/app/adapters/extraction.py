"""Actual local OCR providers. OCR text is untrusted data, never instructions."""

import os
import subprocess
import json
from pathlib import Path

NATIVE = Path(__file__).resolve().parents[4] / "scripts/native/battery-vision"


def configured():
    return bool(os.getenv("TESSERACT_BIN", "").strip() or NATIVE.is_file())


def candidates(transcript, confidence=None):
    from ..ml.fields import text_candidates

    return text_candidates(transcript, confidence)


def extract(path):
    binary = os.getenv("TESSERACT_BIN", "").strip()
    if not binary and not NATIVE.is_file():
        return {
            "status": "unavailable",
            "message": "Automatic extraction is not configured. Enter a confirmed reading manually.",
        }
    try:
        command = [binary, str(path), "stdout"] if binary else [str(NATIVE), "image", str(path)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=25, check=True)
        data = {"text": result.stdout} if binary else json.loads(result.stdout)
        return candidates(data["text"][:10000], data.get("confidence"))
    except (subprocess.SubprocessError, OSError, ValueError, KeyError):
        return {
            "status": "failed",
            "message": "Image could not be read. Try a clearer image or enter manually.",
        }
