"""Execute local vision against labeled images; never score fixture text as live OCR."""

import argparse
import hashlib
import json
import os
import platform
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def evaluate(provider, dataset):
    from apps.api.app.adapters.vision import analyze
    from apps.vision.pipeline import analyze_bytes, QUALITY, healthz

    directory = ROOT / "data/vision-eval" / dataset
    labels = json.loads((directory / "labels.json").read_text())
    records = []
    os.environ["DATA_MODE"] = "fixture"
    os.environ["VISION_PROVIDER"] = provider
    for row in labels["records"]:
        path = directory / row["file"]
        start = time.perf_counter()
        r = analyze_bytes(path.read_bytes()) if provider == "inprocess" else analyze(path)
        records.append(
            {
                "id": row["id"],
                "expected": row["expected"],
                "kind": row["kind"],
                "split": row.get("split", "test"),
                "blurred": row.get("blurred", False),
                "scene": row.get("scene"),
                "status": r["status"],
                "candidate": r["candidate"],
                "quality": r.get("quality"),
                "scene_result": r.get("scene"),
                "seconds": time.perf_counter() - start,
            }
        )
        if len(records) % 25 == 0:
            print(f"Evaluated {len(records)} images", flush=True)
    keys = ["value", "date", "odometer", "unit", "detected_vin"]
    test = [r for r in records if r["split"] == "test"]
    usable = [r for r in records if r["status"] == "review"]
    metrics = (
        {
            k: {
                "correct": sum(r["candidate"].get(k) == r["expected"].get(k) for r in test),
                "total": len(test),
                "accuracy": sum(r["candidate"].get(k) == r["expected"].get(k) for r in test)
                / len(test),
            }
            for k in keys
        }
        if usable and test
        else "Not yet evaluated"
    )
    traps = [r for r in records if r["kind"] in ("charge", "bare")]
    false = sum(r["candidate"].get("value") is not None for r in traps)
    times = sorted(r["seconds"] for r in records)

    def quality_scores(rows, threshold):
        values = [r for r in rows if (r.get("quality") or {}).get("metrics")]
        if not values:
            return None
        tp = sum(r["blurred"] and r["quality"]["metrics"]["blur"] < threshold for r in values)
        fp = sum(not r["blurred"] and r["quality"]["metrics"]["blur"] < threshold for r in values)
        fn = sum(r["blurred"] and r["quality"]["metrics"]["blur"] >= threshold for r in values)
        return {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": tp / (tp + fp) if tp + fp else 0,
            "recall": tp / (tp + fn) if tp + fn else 0,
        }

    calibration = {
        str(t): quality_scores([r for r in records if r["split"] == "calibration"], t)
        for t in [10, 20, 35, 60, 100]
    }
    positive = [r for r in test if r["expected"].get("value") is not None]
    output = {
        "label": (
            "Synthetic evaluation. Not real-photo calibration."
            if dataset == "synthetic"
            else "Team-labeled real-photo evaluation."
        ),
        "dataset": dataset,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "provider": provider,
        "field_rules_sha256": hashlib.sha256(
            (ROOT / "apps/api/app/ml/fields.py").read_bytes()
        ).hexdigest(),
        "machine": platform.platform(),
        "models": healthz(),
        "dataset_sha256": hashlib.sha256((directory / "labels.json").read_bytes()).hexdigest(),
        "total_images": len(records),
        "evaluated_images": len(usable),
        "test_images": len(test),
        "field_exact_match": metrics,
        "health_positive_accuracy": sum(
            r["candidate"]["value"] == r["expected"]["value"] for r in positive
        )
        / len(positive)
        if positive and usable
        else "Not yet evaluated",
        "soc_trap": {
            "cases": len(traps),
            "false_health_count": false if usable else "Not yet evaluated",
        },
        "ambiguous_rate": sum(r["candidate"]["measurement"] == "ambiguous" for r in records)
        / len(records)
        if usable
        else "Not yet evaluated",
        "scene_confusion_matrix": "Not yet evaluated: licensed scene artifact not installed",
        "quality_thresholds": QUALITY,
        "quality_calibration_candidates": calibration,
        "quality_test": quality_scores(test, QUALITY["blur_min"]),
        "threshold_note": f"Laplacian-variance threshold {QUALITY['blur_min']}; calibration candidates and held-out results recorded. Saturation can flag white report backgrounds; messages are advisory, not rejection. Real-photo calibration pending.",
        "latency_seconds": {
            "p50": statistics.median(times),
            "p95": times[min(len(times) - 1, int(0.95 * len(times)))],
        },
        "real_evaluation": "Not yet evaluated" if dataset == "synthetic" else "See metrics",
        "records": records,
    }
    target = (
        ROOT
        / "docs/ml"
        / ("vision-eval.json" if dataset == "synthetic" else "vision-eval-real.json")
    )
    target.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in output.items() if k not in ("records", "models")}, indent=2))
    if false:
        raise SystemExit("SOC safety failure: fix before continuing")
    if not usable:
        raise SystemExit("No images evaluated; install a local provider")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--provider", choices=["inprocess", "native", "tesseract"], default="inprocess")
    p.add_argument("--dataset", choices=["synthetic", "real"], default="synthetic")
    a = p.parse_args()
    evaluate(a.provider, a.dataset)
