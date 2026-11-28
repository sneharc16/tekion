"""Export reviewed local OpenCLIP weights; no model download or network call."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LABELS = (
    "diagnostic_screen",
    "instrument_cluster",
    "charge_screen",
    "printed_report",
    "vin_label",
    "underbody",
    "other",
)
DESCRIPTIONS = (
    "a vehicle diagnostic scan tool showing battery health results",
    "a vehicle instrument cluster with speedometer and odometer",
    "an electric vehicle charging screen showing state of charge",
    "a printed vehicle battery test report",
    "a vehicle VIN label with barcode",
    "the underside and battery enclosure of a vehicle",
    "an unrelated everyday object",
)


def export(checkpoint, expected_sha, output):
    try:
        import torch
        import open_clip
        import numpy as np
        import onnxruntime as ort
    except ImportError as exc:
        raise SystemExit("Install requirements-ml.txt in a Python 3.12 offline-tools venv") from exc
    if hashlib.sha256(checkpoint.read_bytes()).hexdigest() != expected_sha:
        raise SystemExit("Checkpoint SHA256 mismatch")
    output.mkdir(parents=True, exist_ok=True)
    model, _, transform = open_clip.create_model_and_transforms(
        "ViT-B-32", pretrained=str(checkpoint)
    )
    model.eval()
    tokenizer = open_clip.get_tokenizer("ViT-B-32")
    with torch.no_grad():
        rows = []
        for description in DESCRIPTIONS:
            phrases = [
                "A photo of " + description,
                "A close-up of " + description,
                "An image of " + description,
            ]
            features = model.encode_text(tokenizer(phrases))
            features /= features.norm(dim=-1, keepdim=True)
            row = features.mean(dim=0)
            rows.append((row / row.norm()).tolist())
    table = {
        "labels": LABELS,
        "embeddings": rows,
        "checkpoint_sha256": expected_sha,
        "prompts": DESCRIPTIONS,
    }
    text_file = output / "scene-text.json"
    text_file.write_text(json.dumps(table, indent=2) + "\n")
    encoder = output / "scene-encoder.onnx"
    example = torch.zeros(1, 3, 224, 224)
    torch.onnx.export(
        model.visual,
        example,
        str(encoder),
        input_names=["image"],
        output_names=["embedding"],
        opset_version=17,
        dynamo=False,
    )
    # Numerical parity on deterministic nontrivial input; no accuracy claim.
    generator = torch.Generator().manual_seed(7)
    example = torch.rand((1, 3, 224, 224), generator=generator)
    with torch.no_grad():
        expected = model.visual(example).numpy()
    actual = ort.InferenceSession(str(encoder), providers=["CPUExecutionProvider"]).run(
        None, {"image": example.numpy()}
    )[0]
    np.testing.assert_allclose(actual, expected, rtol=1e-3, atol=1e-4)
    from PIL import Image, ImageOps

    mean = [0.48145466, 0.4578275, 0.40821073]
    std = [0.26862954, 0.26130258, 0.27577711]
    sample = Image.new("RGB", (450, 300), (100, 150, 200))
    pixels = (
        np.asarray(ImageOps.fit(sample, (224, 224), Image.Resampling.BICUBIC), dtype=np.float32)
        / 255
    )
    manual = ((pixels - np.array(mean)) / np.array(std)).transpose(2, 0, 1)
    np.testing.assert_allclose(manual, transform(sample).numpy(), atol=1e-5)
    manifest = {
        "model_id": "OpenCLIP-ViT-B-32-laion2B-s34B-b79K",
        "version": "scene-v1",
        "license": "MIT",
        "source": "https://huggingface.co/laion/CLIP-ViT-B-32-laion2B-s34B-b79K",
        "checkpoint_sha256": expected_sha,
        "mean": mean,
        "std": std,
        "encoder": {
            "file": encoder.name,
            "sha256": hashlib.sha256(encoder.read_bytes()).hexdigest(),
        },
        "text": {
            "file": text_file.name,
            "sha256": hashlib.sha256(text_file.read_bytes()).hexdigest(),
        },
        "evaluation": "Not yet evaluated; requires fixed-taxonomy real-photo evaluation before deployment",
    }
    (output / "scene.lock.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        "Exported locally and verified numerical parity. Classification accuracy not yet evaluated."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--checkpoint", type=Path, required=True)
    p.add_argument("--sha256", required=True)
    p.add_argument("--output", type=Path, default=ROOT / "apps/vision/models")
    a = p.parse_args()
    export(a.checkpoint, a.sha256, a.output)
