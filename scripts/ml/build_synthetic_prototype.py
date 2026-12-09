"""Generate original drawings, fit CPU ridge heads, evaluate held-out synthetic scenes.

No downloads, GPU, external datasets or real-photo claims. Weights/images remain ignored.
"""

import argparse
import hashlib
import json
import os
import platform
import random
import time
from datetime import datetime, timezone
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from PIL import Image  # noqa: E402
from ml.synthetic.dataset import draw, icon, distort, LAMPS, SCENES  # noqa: E402
from ml.detectors.eval_detector import iou, evaluate  # noqa: E402
from apps.vision.synthetic import features, classify_crop, regions, VERSION  # noqa: E402


def fit(rows, labels, classes):
    import numpy as np

    x = np.asarray(rows, dtype=np.float64)
    y = np.zeros((len(labels), len(classes)))
    for i, label in enumerate(labels):
        y[i, classes.index(label)] = 1
    # Fixed regularization chosen before test evaluation; no held-out tuning.
    penalty = np.eye(x.shape[1]) * 10
    penalty[-1, -1] = 0.01
    weights = np.linalg.solve(x.T @ x + penalty, x.T @ y)
    return {
        "classes": classes,
        "weights": weights.round(8).tolist(),
        "training_rows": len(rows),
        "ridge_alpha": 10,
    }


def build(n, test_n, seed, ocr_limit):
    started = time.perf_counter()
    out = ROOT / "data/vision-eval/prototype"
    models = ROOT / "apps/vision/models"
    out.mkdir(parents=True, exist_ok=True)
    models.mkdir(parents=True, exist_ok=True)
    samples = {task: [] for task in ["scene", "lamps", "odometer"]}
    labels = {task: [] for task in samples}
    records = []
    seen = set()
    for split, count, split_seed in [("train", n, seed), ("test", test_n, seed + 99991)]:
        for i in range(count):
            image, meta = draw(i, split_seed)
            path = out / f"{split}-{i:04d}.jpg"
            image.save(path, quality=90)
            image = Image.open(path).convert("RGB")
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            if sha in seen:
                raise ValueError("Duplicate image across generated splits")
            seen.add(sha)
            records.append(dict(meta, id=path.stem, file=path.name, split=split, sha256=sha))
            if split != "train":
                continue
            samples["scene"].append(features(image, "scene"))
            labels["scene"].append(meta["scene"])
            for task in ["lamps", "odometer"]:
                for box in regions(image, task):
                    best = max(
                        (
                            (iou(box, obj["bbox"]), obj["label"])
                            for obj in meta["objects"]
                            if (obj["label"] == "odometer") == (task == "odometer")
                        ),
                        default=(0, "background"),
                    )
                    label = best[1] if best[0] >= 0.4 else "background"
                    samples[task].append(features(image.crop(box), task))
                    labels[task].append(label)
        print(f"Generated {count} original {split} drawings", flush=True)
    # Supplement glyph training across drawing scale/brightness/rotation with a separate seed.
    rng = random.Random(seed + 770)
    for i in range(800):
        label = (*LAMPS, "background")[i % 4]
        patch = distort(
            icon(label, rng.randint(48, 80), rng.choice([(240, 180, 30), (245, 95, 35)]), rng), rng
        )
        # Regions' full-image bounds intentionally reject full patches; train on a tight crop.
        gray = patch.convert("L")
        bbox = gray.point(lambda p: 255 if p > 75 else 0).getbbox()
        if bbox:
            x0, y0, x1, y1 = bbox
            pad = round(max(x1 - x0, y1 - y0) * 0.18)
            patch = patch.crop(
                (
                    max(0, x0 - pad),
                    max(0, y0 - pad),
                    min(patch.width, x1 + pad),
                    min(patch.height, y1 + pad),
                )
            )
        samples["lamps"].append(features(patch, "lamps"))
        labels["lamps"].append(label)
    heads = {}
    for task, classes in [
        ("scene", list(SCENES)),
        ("lamps", [*LAMPS, "background"]),
        ("odometer", ["odometer", "background"]),
    ]:
        if set(labels[task]) != set(classes):
            raise ValueError(f"Training missing class for {task}: {set(labels[task])}")
        heads[task] = fit(samples[task], labels[task], classes)
        print(f"Fitted {task}: {len(labels[task])} training rows on CPU", flush=True)
    source_hashes = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [
            Path(__file__),
            ROOT / "ml/synthetic/dataset.py",
            ROOT / "apps/vision/synthetic.py",
        ]
    }
    data = {
        "version": VERSION,
        "training": "synthetic",
        "heads": heads,
        "source_hashes": source_hashes,
        "seed": seed,
        "test_seed": seed + 99991,
        "limitations": "Original simplified glyphs/layouts only; no real-camera validity; no EV-specific lamp classes",
    }
    encoded = json.dumps(data, separators=(",", ":"), allow_nan=False).encode()
    weights = models / "synthetic-prototype.json"
    weights.write_bytes(encoded)
    sha = hashlib.sha256(encoded).hexdigest()
    manifest = {
        "file": weights.name,
        "sha256": sha,
        "version": VERSION,
        "license": "Original project synthetic generator and ridge model; no external dataset",
        "training": "synthetic",
    }
    (models / "synthetic.lock.json").write_text(json.dumps(manifest, indent=2) + "\n")
    # Hash pin is safe to commit; learned weights are never committed.
    (ROOT / "apps/vision/synthetic-models.lock.json").write_text(
        json.dumps(manifest, indent=2) + "\n"
    )
    label_data = {
        "label": "Original synthetic prototype drawings, not real photos",
        "seed": seed,
        "records": records,
        "sources": source_hashes,
    }
    (out / "labels.json").write_text(json.dumps(label_data, indent=2) + "\n")
    os.environ["VISION_SYNTHETIC_MODELS"] = "true"
    from apps.vision.synthetic import detect
    from apps.vision.pipeline import ready, ocr_engine, analyze_bytes

    ocr = ocr_engine() if ready() else None
    confusion = {a: {b: 0 for b in SCENES} for a in SCENES}
    truth = []
    predictions = []
    times = []
    trap_cases = 0
    trap_false = 0
    ocr_count = 0
    for row in [r for r in records if r["split"] == "test"]:
        image = Image.open(out / row["file"]).convert("RGB")
        begin = time.perf_counter()
        predicted, _ = classify_crop(image, "scene", data)
        confusion[row["scene"]][predicted] += 1
        # Real cropped OCR is measured on a bounded held-out subset, never labels substituted.
        use_ocr = row["scene"] == "instrument_cluster" and ocr_count < ocr_limit and ocr
        odo = detect(image, models, "odometer", ocr if use_ocr else None)
        lamps = detect(image, models, "lamps")
        if use_ocr:
            ocr_count += 1
        truth.append(
            {
                "id": row["id"],
                "detections": row["objects"],
                "odometer": {"value": row["odometer"], "unit": row["unit"]} if use_ocr else None,
            }
        )
        dets = []
        for item in odo["detections"] + lamps["detections"]:
            dets.append(
                dict(
                    item,
                    bbox=[
                        v * s
                        for v, s in zip(
                            item["bbox"], [image.width, image.height, image.width, image.height]
                        )
                    ],
                )
            )
        predictions.append(
            {
                "id": row["id"],
                "detections": dets,
                "odometer": {"value": odo["value"], "unit": odo.get("unit")}
                if "value" in odo
                else None,
            }
        )
        if row["scene"] == "charge_screen" and ocr:
            run = analyze_bytes((out / row["file"]).read_bytes())
            trap_cases += 1
            trap_false += run["candidate"].get("value") is not None
        times.append(time.perf_counter() - begin)
    for name, rows in [("truth", truth), ("predictions", predictions)]:
        (out / (name + ".json")).write_text(json.dumps(rows, indent=2) + "\n")
    result = {
        "label": "Synthetic-trained CPU prototype evaluation. Same-generator held-out drawings, not real-photo validation.",
        "version": VERSION,
        "model_sha256": sha,
        "source_hashes": source_hashes,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "machine": platform.platform(),
        "seed": seed,
        "test_seed": seed + 99991,
        "train_images": n,
        "test_images": test_n,
        "glyph_training_rows": 800,
        "heads": {
            k: {"training_rows": v["training_rows"], "classes": v["classes"]}
            for k, v in heads.items()
        },
        "scene_accuracy": sum(confusion[k][k] for k in SCENES) / test_n,
        "scene_confusion_matrix": confusion,
        "detections": evaluate(truth, predictions),
        "soc_trap": {
            "cases": trap_cases,
            "false_health_count": trap_false if trap_cases else "Not yet evaluated",
        },
        "latency_seconds": {
            "p50": sorted(times)[len(times) // 2],
            "p95": sorted(times)[min(len(times) - 1, int(len(times) * 0.95))],
        },
        "elapsed_seconds": time.perf_counter() - started,
        "dataset_sha256": hashlib.sha256((out / "labels.json").read_bytes()).hexdigest(),
        "real_photo_evaluation": "Not yet evaluated",
        "ev_lamp_classes": "Disabled; no EV class in this model",
        "limitations": [
            "Train/test are independent draws of the same original renderer, not independent real-world domains",
            "Fixed ridge alpha 10; no held-out tuning",
            "Region proposals are hand-written color/brightness contours; classification weights are actually learned",
            "Softmax ranking scores are not calibrated probabilities",
            "Only three simplified conventional lamp symbols; no diagnostic claims",
            "Odometer OCR subset and full detection metrics have different denominators; see counts",
            "CPU latency includes cropped OCR/SOC full OCR where requested; not hosted latency",
        ],
    }
    target = ROOT / "docs/ml/synthetic-prototype-eval.json"
    target.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k in ["scene_accuracy", "detections", "soc_trap", "elapsed_seconds"]
            },
            indent=2,
        ),
        flush=True,
    )
    # A handful of visibly synthetic demo examples; full dataset remains ignored.
    seed_dir = ROOT / "data/seed/prototype"
    seed_dir.mkdir(exist_ok=True)
    for scene_name in SCENES:
        row = next(r for r in records if r["split"] == "test" and r["scene"] == scene_name)
        (seed_dir / (scene_name + ".jpg")).write_bytes((out / row["file"]).read_bytes())
    if trap_false:
        raise SystemExit("SOC safety failure: no promotion")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=840)
    p.add_argument("--test-n", type=int, default=280)
    p.add_argument("--seed", type=int, default=23)
    p.add_argument("--ocr-limit", type=int, default=20)
    a = p.parse_args()
    if a.n < 70 or a.test_n < 14 or a.n > 7000 or a.test_n > 1400:
        p.error("Bounded prototype: train70..7000, test14..1400")
    build(a.n, a.test_n, a.seed, a.ocr_limit)
