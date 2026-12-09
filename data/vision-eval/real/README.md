# Team-captured evaluation (not yet evaluated)

Do not commit real images, VINs or raw transcripts. Capture only with appropriate permission, sanitize customer/technician identifiers and keep this directory private. No dataset or model provider receives the image.

Use labels.json with `records` containing: id, file (local relative image), kind (health/charge/both/multiple/bare/vin), split (calibration/test), blurred (human label), scene (diagnostic_screen/instrument_cluster/charge_screen/printed_report/vin_label/underbody/other), expected {value: SOH or null, date: ISO or null, odometer: number or null, unit: mi/km/null, detected_vin: string or null}. Charge-only value is always null even if a large percentage appears. Independently double-review labels. Keep vehicles/test sessions in one split to prevent leakage. For privacy-safe publication of metrics, remove per-record OCR/candidates from shared results.

Run `.venv/bin/python scripts/ml/eval_vision.py --dataset real --provider inprocess` after installing/preparing local weights. Until run: Not yet evaluated. Do not mix synthetic and real metrics.
