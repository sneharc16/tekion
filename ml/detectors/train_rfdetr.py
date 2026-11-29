"""Team GPU entrypoint. Trains allowed variants only; does not upload weights."""

import argparse
import importlib.metadata
import json
import os
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dataset", type=Path)
    p.add_argument("--variant", choices=["nano", "small"], default="nano")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--epochs", type=int, default=40)
    p.add_argument("--batch-size", type=int, default=4)
    p.add_argument("--seed", type=int, default=17)
    args = p.parse_args()
    if os.getenv("DATA_MODE", "fixture") != "live":
        p.error(
            "Training may fetch pretrained artifacts. Set DATA_MODE=live explicitly on the team GPU machine"
        )
    try:
        from rfdetr import RFDETRNano, RFDETRSmall
    except ImportError:
        p.error("Install ml/detectors/requirements-train.txt on the GPU machine")
    if importlib.metadata.version("rfdetr") != "1.12.1":
        p.error("Use the reviewed RF-DETR 1.12.1 pin")
    if args.output.exists():
        p.error("Choose a new training output directory")
    conversion = json.loads((args.dataset / "conversion.json").read_text())
    if conversion["format"] != "contiguous-zero-based-COCO":
        p.error("Run the COCO converter first")
    cls = RFDETRNano if args.variant == "nano" else RFDETRSmall
    model = cls()
    model.train(
        dataset_dir=str(args.dataset),
        epochs=args.epochs,
        batch_size=args.batch_size,
        grad_accum_steps=4,
        lr=1e-4,
        output_dir=str(args.output),
        seed=args.seed,
    )
    # Training/checkpoint selection is validation-only; test split remains held out.
    checkpoint = args.output / "checkpoint_best_total.pth"
    if not checkpoint.is_file():
        raise SystemExit(
            "Inspect training outputs and select the validation-best checkpoint before export"
        )
    trained = cls(pretrain_weights=str(checkpoint))
    exported = trained.export(format="onnx", output_dir=str(args.output / "onnx"))
    (args.output / "training.json").write_text(
        json.dumps(
            {
                "variant": args.variant,
                "rfdetr_version": "1.12.1",
                "seed": args.seed,
                "classes": conversion["classes"],
                "checkpoint": str(checkpoint),
                "export": str(exported),
                "background_slot": -1,
                "evaluation": "Not yet evaluated; run held-out ONNX predictions and eval_detector.py",
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
