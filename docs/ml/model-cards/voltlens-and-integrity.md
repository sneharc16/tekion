# VoltLens and evidence integrity model card

## Intended use

Private technician/manager assistance for photo transcription and evidence review. Never a diagnosis, fraud determination, auto-confirmation, price model or independent certification. Version/artifact provenance comes from each stored run and the model ledger.

## Components

RapidOCR 3.4.2 ONNX performs actual local text detection/recognition; shared original Python rules pair labels and values geometrically. OpenCV computes blur/glare/luminance metrics. Pillow dHash/aHash and original Python VIN check-digit rules produce review flags. Licenses and pinned runtime distributions: [licenses](../licenses.md), [dependency metadata](../dependency-licenses.json). Heavy inference stays out of main API deployment requirements.

Health requires an explicit health label, a valid physical percentage and no charge pairing. Ambiguous/multiple values remain reviewable. Confidence combines OCR scores and pairing factors; it is not calibrated probability of correctness. A complete field list accompanies any visual boxes; text-only fallback has no invented locations. Invalid VIN reads warn; valid mismatches retain the association guard.

## Evaluation and thresholds

[Saved synthetic evaluation](../vision-eval.json) records 300 generated cases, calibration/held-out splits, per-field outcomes and measured CPU latency. Zero false-health among 100 charge-only samples is a finite synthetic result. Blur threshold 35 was selected on calibration examples; held-out precision 66.67% and recall 93.33% do not establish real-camera performance. Glare/exposure thresholds remain provisional. dHash distance 6 is an illustrative similarity-review setting, not a calibrated identity test.

## Not installed / not evaluated

Scene encoder/text artifacts are pending export and in-domain evaluation. No scene accuracy is claimed. Odometer/lamp models have prepared integration only; see the separate detector card. Real photos, Linux container execution and hosted latency are Not yet evaluated. A missing provider/model produces an explicit unavailable state and leaves manual capture usable.

## Risks and fallback

Glare, uncommon layouts, perspective, OCR digit substitutions, ambiguous dates and visually similar unrelated images can mislead proposals. The original attachment and human form remain authoritative. Cross-vehicle reuse requires manager review with a reason; same-vehicle date matches are advisory. Missing EXIF is neutral; camera timezone is unknown. Only capture time is retained from EXIF, not GPS or serial metadata. No model or rule automatically drops evidence.
