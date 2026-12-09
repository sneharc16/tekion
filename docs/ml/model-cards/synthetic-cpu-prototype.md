# Synthetic CPU prototype · synthetic-cpu-v1

Owner-approved Dec 2, 2026 continuation of the Nov 30 prototype direction: no GPU, external datasets or required team photos. This changes prototype scope, not the evidence invariants. The original OpenCLIP/RF-DETR paths remain prepared but uninstalled. This model does not claim either architecture.

## Model and data

Original Pillow renderer produces seven scene classes and simplified dashboard symbols, all watermarked SYNTHETIC SAMPLE. No OEM logo, diagnostic certificate, third-party image dataset or pretrained scene/detector weights are used. Pillow's bundled font is used; no proprietary font is redistributed.

Three ridge-regression classification heads fit on the CPU using NumPy: scene, lamp-crop and odometer-crop. Scene features are coarse RGB/edge grids; crop features use contrast-normalized luminance and aspect ratio. Contour proposals use OpenCV color/brightness rules, not a trained localization network. Scores are uncalibrated rankings. Fixed regularization alpha 10 was chosen before held-out evaluation.

Training uses 840 scene drawings plus 800 independently generated glyph crops. Held-out 280 scenes use a different deterministic seed, with byte-duplicate rejection across splits. Both sets share the renderer, layouts and symbol vocabulary; this is an easy synthetic domain, not a test of generalization to photographed dashboards. There are no EV-specific classes.

## Executed results

[Actual saved JSON](../synthetic-prototype-eval.json), including source hashes, dataset hash, model hash, seeds, per-class counts and machine. Scene accuracy 99.64%; combined four-class region mAP50 89.11%. Odometer localization recall 77.5%; exact mileage plus unit 45% over 20 images using actual cropped RapidOCR. SOC false-health 0/40. These numbers came from executed code and include failures; no missing OCR result was replaced by ground truth.

The three lamps are master warning, charging-system warning and low-tire-pressure, drawn as simplified original symbols. Positive held-out counts are small (18–20 per lamp), so percentages should not be generalized. Real-photo precision/recall, EV lamps, real dealer outcomes and target-host latency remain Not yet evaluated.

## Runtime and privacy

Explicit `VISION_SYNTHETIC_MODELS=true` enables installed hash-verified artifacts. `./scripts/start.sh --synthetic-prototype` enables local inprocess inference for that launch after readiness checks. Default remains off. Model files and full generated dataset are gitignored; only a manifest hash, evaluation JSON, code and seven watermarked sample images are committed. Rebuilding can produce a different manifest if code/font/library versions differ; regenerate evaluation and ledger together.

Artifacts are size/path/version/class checked and their actual contents rehashed on lookup, including after tampering without a manifest change. Scene hints cannot set a measurement type. Detector outputs are private proposals and integrity flags retain synthetic disclosure. Buyer report schema is unchanged. Manual entry is always available. Nothing confirms, excludes, changes prices or publishes autonomously.

## Reproduce

Use README's CPU prototype commands. Dependencies are already isolated in `apps/vision/requirements.txt`; no heavy package was added to main API requirements. Full dataset, truth and predictions live in ignored `data/vision-eval/prototype`; weights in ignored `apps/vision/models`. No external upload, model download or GPU access is required by the builder.
