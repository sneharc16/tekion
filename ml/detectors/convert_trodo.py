"""TRODO Roboflow COCO export boundary; raw Mendeley annotation conversion is unverified."""

import argparse
from pathlib import Path
from ml.detectors.convert_roboflow import convert


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    if not (args.source / "train/_annotations.coco.json").is_file():
        parser.error(
            "Raw TRODO annotation format has not been inspected. Supply a reviewed Roboflow COCO export; do not infer boxes from mileage labels."
        )
    convert(args.source, args.target)
