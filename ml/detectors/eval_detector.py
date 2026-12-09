"""Score saved held-out detections. No fabricated model inference or training metrics."""

import argparse
import hashlib
import json
from pathlib import Path


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    intersection = max(0, x1 - x0) * max(0, y1 - y0)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - intersection
    return intersection / union if union else 0


def evaluate(truth, predictions):
    labels = sorted({d["label"] for row in truth for d in row["detections"]})
    if len({r["id"] for r in truth}) != len(truth) or {r["id"] for r in truth} != {
        r["id"] for r in predictions
    }:
        raise ValueError(
            "Predictions must cover each held-out image exactly once, including negatives"
        )
    if len(truth) != len(predictions):
        raise ValueError("Duplicate prediction image ids")
    classes = {}
    for label in labels:
        targets = {
            (row["id"], i): d
            for row in truth
            for i, d in enumerate(row["detections"])
            if d["label"] == label
        }
        ranked = sorted(
            [(r["id"], d) for r in predictions for d in r["detections"] if d["label"] == label],
            key=lambda pair: -pair[1]["score"],
        )
        used, curve, tp = set(), [], 0
        for index, (image, pred) in enumerate(ranked):
            matches = [
                (iou(pred["bbox"], d["bbox"]), key)
                for key, d in targets.items()
                if key[0] == image and key not in used
            ]
            best = max(matches, default=(0, None))
            if best[0] >= 0.5:
                used.add(best[1])
                tp += 1
            curve.append((tp / len(targets), tp / (index + 1)))
        ap = sum(max((p for r, p in curve if r >= k / 100), default=0) for k in range(101)) / 101
        classes[label] = {
            "ground_truth": len(targets),
            "predictions": len(ranked),
            "precision": tp / len(ranked) if ranked else 0,
            "recall": tp / len(targets),
            "ap50": ap,
        }
    predicted = {r["id"]: r for r in predictions}
    mileage = [r for r in truth if r.get("odometer") is not None]
    return {
        "images": len(truth),
        "per_class": classes,
        "mAP50": sum(c["ap50"] for c in classes.values()) / len(classes) if classes else None,
        "odometer_exact_match": sum(
            predicted[r["id"]].get("odometer") == r["odometer"] for r in mileage
        )
        / len(mileage)
        if mileage
        else None,
        "odometer_images": len(mileage),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("truth", type=Path)
    p.add_argument("predictions", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument(
        "--dataset-label", required=True, help="Name/version and synthetic or real status"
    )
    p.add_argument("--model-sha256", required=True)
    args = p.parse_args()
    result = evaluate(json.loads(args.truth.read_text()), json.loads(args.predictions.read_text()))
    result.update(
        dataset=args.dataset_label,
        model_sha256=args.model_sha256,
        truth_sha256=hashlib.sha256(args.truth.read_bytes()).hexdigest(),
        predictions_sha256=hashlib.sha256(args.predictions.read_bytes()).hexdigest(),
    )
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
