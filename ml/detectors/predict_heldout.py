"""Run the pinned ONNX on every held-out COCO image, saving complete prediction records."""

import argparse
import json
from pathlib import Path
from PIL import Image
from apps.vision.detectors import detect, artifact
from apps.vision.pipeline import ocr_engine, ready

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("split", type=Path)
    p.add_argument("--task", choices=["lamps", "odometer"], required=True)
    p.add_argument("--models", type=Path, default=Path("apps/vision/models"))
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if not artifact(args.models, args.task):
        p.error("Install a hash-pinned reviewed detector and manifest first")
    if args.output.exists():
        p.error("Choose a new output directory")
    dataset = json.loads((args.split / "_annotations.coco.json").read_text())
    categories = {c["id"]: c["name"] for c in dataset["categories"]}
    truth, predictions = [], []
    for image in dataset["images"]:
        path = (args.split / image["file_name"]).resolve()
        if not path.is_relative_to(args.split.resolve()):
            p.error("Unsafe image path")
        im = Image.open(path).convert("RGB")
        result = detect(im, args.models, args.task, ocr_engine() if ready() else None)
        predictions.append(
            {
                "id": image["id"],
                "detections": [
                    {
                        **d,
                        "bbox": [
                            d["bbox"][0] * im.width,
                            d["bbox"][1] * im.height,
                            d["bbox"][2] * im.width,
                            d["bbox"][3] * im.height,
                        ],
                    }
                    for d in result["detections"]
                ],
                "odometer": {"value": result["value"], "unit": result.get("unit")}
                if result.get("value") is not None
                else None,
            }
        )
        boxes = []
        for ann in dataset["annotations"]:
            if ann["image_id"] == image["id"]:
                x, y, w, h = ann["bbox"]
                boxes.append(
                    {"label": categories[ann["category_id"]], "bbox": [x, y, x + w, y + h]}
                )
        truth.append({"id": image["id"], "detections": boxes, "odometer": image.get("odometer")})
    args.output.mkdir(parents=True)
    for name, data in [("truth", truth), ("predictions", predictions)]:
        (args.output / (name + ".json")).write_text(
            json.dumps(data, indent=2, allow_nan=False) + "\n"
        )
