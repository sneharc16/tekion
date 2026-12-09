# Optional cluster detectors

Status: **not installed / not yet evaluated**. Integration and offline training scripts are implemented; no trained odometer or lamp weights exist in this repository. There are no genuine detector accuracy, recall or latency results to report.

Framework boundary: RF-DETR 1.12.1 Nano/Small only (Apache-2.0), offline GPU training. Runtime uses pinned ONNX via ONNX Runtime, OpenCV preprocessing and existing RapidOCR for one detected odometer crop. Custom contiguous class IDs and explicit background slot are required. A model with an unrecognized manifest/layout/hash stays unavailable. Optional task failure does not confirm or alter evidence.

Data: team-provided CC BY 4.0 TRODO/Roboflow exports, plus team EV warning-lamp labels. Raw TRODO archive format remains uninspected/blocked. Dataset images and model weights are ignored, never committed. The ten conventional warning classes cannot be advertised as EV-fault diagnosis. EV classes need 60 labelled images and recorded held-out recall before activation. Illuminated lamps can be self-tests, reflections or unrelated warnings; a photo flag is not a diagnosis.

Private proposal outputs contain boxes, scores, provenance and review flags. Odometer values need an explicit visible unit; comparison against confirmed history and typed values only flags inconsistencies. Price, evidence eligibility, report publication and confirmed readings remain under existing deterministic/human controls.

Reproducible team commands, schema, citations and known gaps: `ml/detectors/README.md`. Unit tests exercise synthetic tensors/fixtures; they are not model evaluations.
