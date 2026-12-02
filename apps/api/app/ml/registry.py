"""Staff-only model ledger. Availability and saved evaluation are separate facts."""

import hashlib
import json
import os
from pathlib import Path
from ..adapters import vision

HERE = Path(__file__).parent


def entry(id, name, version, task, status, license, data, limitations, fallback, file=None):
    path = HERE / file if file else None
    return {
        "id": id,
        "name": name,
        "version": version,
        "task": task,
        "status": status,
        "licence": license,
        "data": data,
        "eval_path": None,
        "artifact_sha256": hashlib.sha256(path.read_bytes()).hexdigest()
        if path and path.is_file()
        else None,
        "rule_version": version,
        "limitations": limitations,
        "fallback": fallback,
    }


def registry():
    return [
        entry(
            "field-rules",
            "VoltLens field rules",
            "fields-v1",
            "Typed health/charge/date/distance proposals",
            "active",
            "Original project rules",
            "OCR text and layout; synthetic evaluation",
            "Ambiguous text stays unresolved. Charge never fills health.",
            "Manual entry and confirmation",
            "fields.py",
        ),
        entry(
            "scene",
            "Scene classifier",
            None,
            "Image scene hint",
            "not_installed",
            "MIT (reviewed optional OpenCLIP weight)",
            "Optional OpenCLIP; no exported artifacts installed by default",
            "Scene does not establish measurement type. Not yet evaluated.",
            "No scene suggestion",
        ),
        entry(
            "ocr-provider",
            "Photo text recognition",
            None,
            "OCR proposals",
            "not_installed",
            "Apache-2.0 (RapidOCR); system provider terms vary",
            "Local OCR or team-hosted service",
            "Saved synthetic metrics belong to the evaluated RapidOCR provider, not every fallback.",
            "Native/Tesseract when configured, otherwise manual entry",
        ),
        entry(
            "quality-gate",
            "Photo quality hints",
            "quality-v1",
            "Blur/exposure/glare review",
            "not_installed",
            "Apache-2.0 (OpenCV)",
            "Synthetic calibration split",
            "Provisional thresholds; does not certify readability.",
            "Visual staff review",
        ),
        entry(
            "dhash-integrity",
            "Image reuse checks",
            "image-integrity-v1",
            "Private image similarity flags",
            "active",
            "Original rules; Pillow HPND",
            "Dealer-scoped attachments",
            "Similarity is not proof of reuse or fraud.",
            "Original source review",
            "integrity.py",
        ),
        entry(
            "vin-check",
            "VIN check digit",
            "vin-check-v1",
            "VIN transcription validation",
            "active",
            "Original standards-based rules",
            "OCR/barcodes; ISO 3779/US check digit",
            "A valid check digit does not verify ownership or vehicle identity.",
            "Manual identity review",
            "vin.py",
        ),
        entry(
            "kalman-v2-shadow",
            "Bayesian shadow tracker",
            "kalman-config-v1",
            "Advisory health distribution",
            "shadow" if os.getenv("ML_SHADOW_ENABLED", "true").lower() == "true" else "disabled",
            "Original project model",
            "Synthetic parametric and BLAST scenario backtests",
            "Nominal bands undercovered; not real-world calibrated or used for pricing.",
            "interval-v1 remains the decision engine",
            "kalman.py",
        ),
        entry(
            "cohort-v1",
            "Modeled pack context",
            "cohort-v1",
            "Physics scenario lookup",
            "experimental" if os.getenv("COHORT_ENABLED", "true").lower() == "true" else "disabled",
            "BLAST BSD-3-style / PyPI Apache discrepancy; Open-Meteo CC BY 4.0",
            "BLAST-Lite 1.1.3; 2025 ambient weather; two duty profiles",
            "Unverified chemistry and climate proxies; not vehicle health.",
            "Unknown context; measured health remains unchanged",
            "artifacts/cohort_v1.json",
        ),
        entry(
            "odometer",
            "Odometer detector",
            None,
            "Region detection and cropped OCR",
            "not_installed",
            "Apache-2.0 Nano/Small only; data CC BY 4.0",
            "Team-trained TRODO/COCO export, not installed",
            "No trained metrics; missing units stay unknown.",
            "Staff reads the image",
        ),
        entry(
            "lamps",
            "Warning-lamp detector",
            None,
            "Private inspection flags",
            "not_installed",
            "Apache-2.0 Nano/Small only; data CC BY 4.0",
            "Team-trained lamp dataset, not installed",
            "EV classes require labelled data/held-out evaluation. Not a diagnosis.",
            "Qualified visual/diagnostic inspection",
        ),
        entry(
            "scan-log-parser",
            "Scan-tool log rules",
            "scan-log-v1",
            "CSV proposals",
            "active",
            "Original project rules",
            "Named generic presets, manual mapping; synthetic fixtures",
            "SOC-derived energy never becomes SOH without reviewed capacity reference.",
            "Manual reviewed entry",
            "scan_logs.py",
        ),
    ]


def model_ledger(client=None):
    # Fixture mode must never call a service, even if URL/secret exist.
    health, provider = {}, "unavailable"
    choice = os.getenv("VISION_PROVIDER", "auto")
    if (
        choice in {"auto", "service"}
        and os.getenv("DATA_MODE", "fixture") == "live"
        and os.getenv("VISION_SERVICE_URL")
        and len(os.getenv("VISION_SERVICE_SECRET", "")) >= 32
    ):
        import httpx

        try:
            if client is None:
                with httpx.Client(timeout=2, follow_redirects=False) as owned:
                    return model_ledger(owned)
            response = client.get(os.environ["VISION_SERVICE_URL"].rstrip("/") + "/healthz")
            response.raise_for_status()
            if len(response.content) > 100000:
                raise ValueError("Health response too large")
            health = response.json()
            if not isinstance(health, dict):
                raise ValueError("Invalid health response")
            provider = "team service"
        except (httpx.HTTPError, ValueError):
            health = {}
    if not health and choice in {"auto", "inprocess"}:
        try:
            from apps.vision.pipeline import healthz

            health = healthz()
            provider = "local service modules"
        except (ImportError, OSError, ValueError, KeyError):
            pass
    records = registry()
    evaluations = json.loads((HERE / "artifacts/ledger_evaluations.json").read_text())
    tasks = health.get("tasks", {}) if isinstance(health.get("tasks", {}), dict) else {}
    models = health.get("models", []) if isinstance(health.get("models", []), list) else []
    model_map = {m["id"]: m for m in models if isinstance(m, dict) and isinstance(m.get("id"), str)}
    for record in records:
        task = {"ocr-provider": "ocr", "quality-gate": "quality"}.get(record["id"], record["id"])
        info = model_map.get("rapidocr" if task == "ocr" else task, {})
        if task in {"ocr", "quality", "scene", "odometer", "lamps"} and tasks.get(task) in {
            "active",
            "experimental",
        }:
            record["status"] = "active" if task in {"ocr", "quality"} else "experimental"
            record["version"] = info.get("version") or record["version"]
            record["artifact_sha256"] = info.get("artifact_sha256") or (
                hashlib.sha256(json.dumps(info["artifacts"], sort_keys=True).encode()).hexdigest()
                if info.get("artifacts")
                else None
            )
            record["provider"] = provider
            if info.get("synthetic") is True:
                record["data"] = "Original synthetic drawings; CPU-trained ridge classifier"
                record["licence"] = "Original project generator/model; no external dataset"
                record["limitations"] = (
                    "Synthetic-trained prototype. Real-photo accuracy not evaluated; scores are uncalibrated. No EV-specific lamp classes."
                )
                record["synthetic"] = True
                record["name"] = "Synthetic prototype · " + record["name"]
        if (
            record["id"] == "ocr-provider"
            and record["status"] == "not_installed"
            and choice in {"auto", "native", "tesseract"}
            and (
                (choice != "tesseract" and vision.extraction.NATIVE.is_file())
                or (choice != "native" and bool(os.getenv("TESSERACT_BIN", "").strip()))
            )
        ):
            record.update(
                status="active",
                provider="Configured provider chain; runtime request records actual provider",
            )
        synthetic_eval = evaluations.get("synthetic-" + record["id"])
        if (
            record.get("synthetic")
            and synthetic_eval
            and synthetic_eval.get("model_sha256") == record["artifact_sha256"]
        ):
            record["evaluation"] = synthetic_eval
            record["eval_path"] = synthetic_eval["source"]
            continue
        if record["id"] in evaluations:
            record["evaluation"] = evaluations[record["id"]]
            record["eval_path"] = record["evaluation"]["source"]
        else:
            record["evaluation"] = {"label": "Not yet evaluated", "metrics": ["Not yet evaluated"]}
    return {"models": records, "message": "AI proposes. Evidence decides. A person confirms."}
