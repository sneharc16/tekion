"""Explicit team-weight download with SHA pins; fixture mode never contacts a host."""

import hashlib
import json
import os
from pathlib import Path
from urllib.parse import urlparse
import httpx

ROOT = Path(__file__).resolve().parents[2]


def fetch(entry, directory, client):
    directory = Path(directory).resolve()
    target = (directory / entry["file"]).resolve()
    if not target.is_relative_to(directory) or len(entry.get("sha256", "")) != 64:
        raise ValueError("Review a safe filename and exact SHA-256 pin first")
    if target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() == entry["sha256"]:
        return "cached"
    if os.getenv("DATA_MODE", "fixture") != "live":
        raise ValueError("Fixture mode: model download disabled")
    url = entry.get("url", "")
    if urlparse(url).scheme != "https" or urlparse(url).hostname != "huggingface.co":
        raise ValueError("Supply a reviewed HTTPS team Hugging Face resolve URL")
    # A temporary file is promoted only after successful hash verification.
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".part")
    digest, total = hashlib.sha256(), 0
    try:
        with (
            client.stream("GET", url, follow_redirects=True) as response,
            temporary.open("wb") as stream,
        ):
            response.raise_for_status()
            for chunk in response.iter_bytes():
                total += len(chunk)
                if total > 500 * 1024 * 1024:
                    raise ValueError("Model exceeds 500 MB limit")
                stream.write(chunk)
                digest.update(chunk)
        if digest.hexdigest() != entry["sha256"]:
            raise ValueError("Model hash mismatch; existing artifact preserved")
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return "downloaded"


if __name__ == "__main__":
    manifest = json.loads((ROOT / "apps/vision/models.lock.json").read_text())
    with httpx.Client(timeout=60) as client:
        for task in ("odometer", "lamps"):
            entry = manifest[task]
            if entry.get("status") == "not_installed":
                print(f"{task}: no reviewed weight pin; skipped")
                continue
            print(task, fetch(entry, ROOT / "apps/vision/models", client))
            (ROOT / f"apps/vision/models/{task}.lock.json").write_text(
                json.dumps(entry, indent=2) + "\n"
            )
