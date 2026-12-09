# Cluster detectors · prepared for team training

No detector has been trained or evaluated in this build. The service reports `model_not_installed`; it never substitutes fixture detections. Unit tests use explicitly synthetic boxes to verify contracts, class gates and metric arithmetic.

## Sources and format boundary

- [TRODO v1](https://data.mendeley.com/datasets/6y8m379mkt/1), Yürekli, Yılmazel and Mouheb, CC BY 4.0. The public description provides image/type/mileage labels; the raw archive/annotations were not accessible for inspection in this run. **Raw TRODO conversion is BLOCKED pending archive inspection.** `convert_trodo` accepts only a team-supplied reviewed COCO export and explicitly rejects an uninspected raw directory. Never manufacture region boxes from mileage labels.
- [Car Dashboard Icons](https://universe.roboflow.com/test-ogkz5/car-dashboard-icons), CC BY 4.0. The public export page documents COCO JSON, images/annotations/categories and train/valid/test split folders. Use COCO export; no hosted inference APIs or account tokens are used. Original human-readable classes need the reviewed `lamp-class-map.json`; adjust explicitly if an export differs.
- [RF-DETR 1.12.1](https://pypi.org/project/rfdetr/1.12.1/), Apache-2.0 Nano/Small only. Official [ONNX guide](https://rfdetr.roboflow.com/latest/exports/onnx/) documents normalized cxcywh `dets` and raw class-logit `labels` outputs. Our custom dataset is remapped to zero-based contiguous class IDs with final background slot. Runtime never imports RF-DETR or PyTorch. Export/training have not been executed here.

No dataset downloads are automated. Preserve licence notices, attribution and version for each team export. Split by source vehicle/capture session before augmentation; byte-duplicate detection alone cannot establish independence. The converter catches exact content overlap and unsafe paths but cannot detect all visually correlated photos.

## Team GPU commands

From repository root in a separate Python 3.12 environment (or open `train_on_colab.ipynb` after copying the repository):

```sh
python -m pip install -r ml/detectors/requirements-train.txt
python -m ml.detectors.convert_roboflow /path/licensed-export /path/normalized --class-map ml/detectors/lamp-class-map.json
DATA_MODE=live python -m ml.detectors.train_rfdetr /path/normalized --variant nano --output /path/training
```

For odometer-region data, omit `--class-map` after ensuring the single class is `odometer`. Training only allows Nano/Small. Expected output: validation-selected checkpoint, local ONNX export and training.json. If the selected package produces another checkpoint name, inspect it and update the selection explicitly. No upload is performed.

Create `apps/vision/models/lamps.lock.json` or `odometer.lock.json` only after local/native ONNX parity checks, using actual hashes and reviewed class order:

```json
{
  "status": "experimental",
  "file": "lamps.onnx",
  "sha256": "ACTUAL_64_CHARACTER_SHA256",
  "url": "https://huggingface.co/TEAM/REPO/resolve/IMMUTABLE_REVISION/lamps.onnx",
  "variant": "nano",
  "license": "Apache-2.0",
  "version": "team-lamps-v1",
  "background_slot": -1,
  "classes": ["master_warning"],
  "threshold": 0.5,
  "evaluation": {}
}
```

This example is a schema, **not an installed model pin**. Classes must exactly match the exported model. Put the reviewed entry in `apps/vision/models.lock.json` for explicit `DATA_MODE=live python scripts/ml/fetch_models.py`; downloads verify SHA before replacing files. Existing OCR weights keep their separate prepare script. Commit only manifests, never weights or datasets.

```sh
python -m ml.detectors.predict_heldout /path/normalized/test --task lamps --output /path/evaluation
python -m ml.detectors.eval_detector /path/evaluation/truth.json /path/evaluation/predictions.json --output docs/ml/lamp-eval.json --dataset-label 'Real held-out team export v1' --model-sha256 ACTUAL_SHA256
```

Evaluator input is a list of `{id, detections:[{label,bbox:[x0,y0,x1,y1],score}], odometer:{value,unit}|null}`. Truth detections omit score; pixel coordinates are used by both. Include every negative image. Mileage exact match is produced only when reviewed image metadata supplies mileage and units; missing mileage labels produce null, not 100% accuracy. The evaluator reports per-class precision/recall and 101-point interpolated AP at IoU 0.5. It is not full COCO mAP50–95. Keep the held-out image set, prediction file and model hashes alongside the result.

EV classes `ev_system_warning`, `reduced_power`, `hv_battery_temperature` stay disabled unless that class's manifest evaluation has at least 60 labelled images, a positive held-out image count, recorded positive recall and evaluation SHA. Counts and metrics must come from the team's saved evaluation, not this example. No minimum recall acceptance threshold was specified in the brief; a production threshold still needs domain review.

After installation, service `/healthz` reports hashes/status; optional detectors supply private draft flags. Missing units stay unknown. Detector proposals never overwrite entered values or block confirmation. Real reading odometer consistency guards remain in the existing human-confirmation path. All deployed performance, class recall, mileage accuracy and Linux/GPU export parity are **Not yet evaluated**.
