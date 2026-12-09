"""Copy already-installed Apache-2.0 OCR artifacts; verify reviewed SHA pins. No network."""

import hashlib
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]


def main():
    lock = json.loads((ROOT / "apps/vision/models.lock.json").read_text())
    if importlib.metadata.version("rapidocr") != lock["rapidocr_version"]:
        raise SystemExit("Install the pinned vision requirements first")
    source = Path(importlib.util.find_spec("rapidocr").origin).parent / "models"
    target = ROOT / "apps/vision/models"
    target.mkdir(exist_ok=True)
    for entry in lock["ocr"].values():
        original = source / entry["file"]
        if hashlib.sha256(original.read_bytes()).hexdigest() != entry["sha256"]:
            raise SystemExit("OCR artifact hash mismatch; do not replace pins automatically")
        shutil.copyfile(original, target / entry["file"])
    (target / "ocr.lock.json").write_text(json.dumps(lock["ocr"], indent=2) + "\n")
    print("Three local OCR artifacts verified and prepared. No download performed.")


if __name__ == "__main__":
    main()
