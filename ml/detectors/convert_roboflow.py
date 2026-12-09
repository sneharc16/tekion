"""Validate and normalize a local Roboflow COCO JSON export. No dataset downloads."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path


def convert(source, target, class_map=None):
    source, target = Path(source).resolve(), Path(target).resolve()
    if target.exists():
        raise ValueError("Choose a new output directory; conversion never overwrites a dataset")
    prepared, seen = [], {}
    categories = None
    for split in ("train", "valid", "test"):
        folder = source / split
        data = json.loads((folder / "_annotations.coco.json").read_text())
        mapping = {
            c["id"]: i for i, c in enumerate(sorted(data["categories"], key=lambda c: c["id"]))
        }
        labels = [c["name"] for c in sorted(data["categories"], key=lambda c: c["id"])]
        if class_map is not None:
            if any(label not in class_map for label in labels):
                raise ValueError("Every dataset class requires an explicit reviewed mapping")
            labels = [class_map[label] for label in labels]
            if len(set(labels)) != len(labels):
                raise ValueError("Class mapping must not merge distinct categories")
        if categories is not None and labels != categories:
            raise ValueError("All splits must have identical class order")
        categories = labels
        images = {}
        for item in data["images"]:
            path = (folder / item["file_name"]).resolve()
            if not path.is_relative_to(folder) or not path.is_file():
                raise ValueError("Unsafe or missing image path")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest in seen and seen[digest] != split:
                raise ValueError("Image content leaks across held-out splits")
            seen[digest] = split
            images[item["id"]] = item
        for ann in data["annotations"]:
            image = images[ann["image_id"]]
            x, y, width, height = ann["bbox"]
            if not (
                0 <= x < image["width"]
                and 0 <= y < image["height"]
                and width > 0
                and height > 0
                and x + width <= image["width"]
                and y + height <= image["height"]
            ):
                raise ValueError("Invalid COCO bounding box")
            ann["category_id"] = mapping[ann["category_id"]]
            ann["area"] = width * height
            ann.setdefault("iscrowd", 0)
        data["categories"] = [
            {"id": i, "name": name, "supercategory": "cluster"} for i, name in enumerate(labels)
        ]
        prepared.append((split, data))
    for split, data in prepared:
        out = target / split
        out.mkdir(parents=True)
        for item in data["images"]:
            dest = out / item["file_name"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / split / item["file_name"], dest)
        (out / "_annotations.coco.json").write_text(json.dumps(data))
    manifest = {
        "format": "contiguous-zero-based-COCO",
        "classes": categories,
        "split_images": {s: len(d["images"]) for s, d in prepared},
        "source": str(source),
        "label": "Local export; team must record dataset license and vehicle-level split review",
    }
    (target / "conversion.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("target")
    p.add_argument("--class-map", type=Path)
    args = p.parse_args()
    print(
        json.dumps(
            convert(
                args.source,
                args.target,
                json.loads(args.class_map.read_text()) if args.class_map else None,
            ),
            indent=2,
        )
    )
