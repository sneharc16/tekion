"""Choose blur threshold on calibration rows only; rescore held-out raw metrics."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / "docs/ml/vision-eval.json"
data = json.loads(path.read_text())
candidates = data["quality_calibration_candidates"]
# Maximize recall first, then precision; smallest threshold breaks ties.
chosen = max(
    candidates, key=lambda k: (candidates[k]["recall"], candidates[k]["precision"], -float(k))
)
threshold = float(chosen)
rows = [r for r in data["records"] if r["split"] == "test"]
tp = sum(r["blurred"] and r["quality"]["metrics"]["blur"] < threshold for r in rows)
fp = sum(not r["blurred"] and r["quality"]["metrics"]["blur"] < threshold for r in rows)
fn = sum(r["blurred"] and r["quality"]["metrics"]["blur"] >= threshold for r in rows)
data["quality_inference_thresholds"] = data["quality_thresholds"].copy()
data["quality_thresholds"]["blur_min"] = threshold
data["quality_test"] = {
    "tp": tp,
    "fp": fp,
    "fn": fn,
    "precision": tp / (tp + fp) if tp + fp else 0,
    "recall": tp / (tp + fn) if tp + fn else 0,
}
data["threshold_note"] = (
    "Blur threshold selected on 60 synthetic calibration images: maximize recall, then precision, then smallest threshold. Held-out quality metrics rescore saved Laplacian values; raw per-image inference messages/config remain as originally run. Exposure/glare/size remain provisional. Real-photo calibration pending; messages are advisory."
)
path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
print(json.dumps({"selected_blur_threshold": threshold, "held_out": data["quality_test"]}))
