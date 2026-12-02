"""Copy compact measured summaries from actual saved evaluation outputs, not hand-entered metrics."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def summary(name, metrics):
    path = ROOT / f"docs/ml/{name}.json"
    data = json.loads(path.read_text())
    return {
        "source": f"docs/ml/{name}.json",
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "label": data["label"],
        "metrics": metrics(data),
    }


def main():
    vision = summary(
        "vision-eval",
        lambda r: [
            f"Synthetic health exact match: {100 * r['health_positive_accuracy']:.2f}%",
            f"SOC-trap false health: {r['soc_trap']['false_health_count']} / {r['soc_trap']['cases']} synthetic cases",
            f"Held-out synthetic images: {r['test_images']}",
            "Real photos: Not yet evaluated",
        ],
    )
    quality = summary(
        "vision-eval",
        lambda r: [
            f"Synthetic blur precision: {100 * r['quality_test']['precision']:.2f}%",
            f"Synthetic blur recall: {100 * r['quality_test']['recall']:.2f}%",
            "Real-photo thresholds: Not yet evaluated",
        ],
    )
    backtest = summary(
        "backtest",
        lambda r: [
            f"Synthetic trajectories: {r['trajectories']}",
            f"Generator: {r['generator']}",
            *[f"{k} truth coverage: {100 * v['coverage']:.2f}%" for k, v in r["overall"].items()],
            "Real dealer calibration: Not yet evaluated",
        ],
    )
    cohort = summary(
        "cohort-build",
        lambda r: [
            f"Completed scenario simulations: {r['completed_cases']}",
            "Real vehicle prediction accuracy: Not yet evaluated",
        ],
    )
    result = {
        "field-rules": vision,
        "ocr-provider": vision,
        "quality-gate": quality,
        "kalman-v2-shadow": backtest,
        "cohort-v1": cohort,
    }
    prototype = ROOT / "docs/ml/synthetic-prototype-eval.json"
    if prototype.is_file():
        data = json.loads(prototype.read_text())
        for task in ("scene", "odometer", "lamps"):
            measured = summary(
                "synthetic-prototype-eval",
                lambda r: [
                    f"Same-generator synthetic held-out images: {r['test_images']}",
                    f"Synthetic scene accuracy: {100 * r['scene_accuracy']:.2f}%",
                    f"Synthetic region mAP50 (all four classes): {100 * r['detections']['mAP50']:.2f}%",
                    f"Synthetic odometer exact match: {100 * r['detections']['odometer_exact_match']:.2f}% on {r['detections']['odometer_images']} images",
                    f"SOC-trap false health: {r['soc_trap']['false_health_count']} / {r['soc_trap']['cases']} synthetic cases",
                    "Real photos: Not yet evaluated; simplified original drawings only",
                ],
            )
            measured["model_sha256"] = data["model_sha256"]
            result["synthetic-" + task] = measured
    (ROOT / "apps/api/app/ml/artifacts/ledger_evaluations.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
