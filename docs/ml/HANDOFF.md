# Current prototype path (Dec 2, 2026)

The owner has no GPU or external image datasets and approved a CPU synthetic alternative. Start with README's `build_synthetic_prototype.py` and `./scripts/start.sh --synthetic-prototype` commands. Original scene export and RF-DETR GPU steps below are now deferred research/real-photo follow-up, not prerequisites for this prototype. All real-photo claims remain Not yet evaluated. Council is queued in COUNCIL_PROMPT.md after the prototype checkpoint.

# Intelligence handoff — Nov 30, 2026

Branch: `feature/voltvault-intelligence`. Local source and artifacts only; no push, PR, deployment, weight upload or working-data reset was performed. All seeded inventory is synthetic. [Acceptance matrix](../prd-addendum-intelligence.md) separates implementation from pending model/data validation.

## Run the product

From the repository root:

```sh
python3 -m venv .venv
.venv/bin/pip install -r apps/api/requirements.lock -r apps/api/requirements-dev.txt
npm ci
./scripts/start.sh
```

Open http://localhost:5173; choose a seeded role. Existing `.env` and working data are retained. On a fresh installation copy `.env.example` to `.env` first. Do not run reset to upgrade. `start.sh` loads `.env`, which takes precedence over conflicting shell exports; edit that file deliberately or launch Uvicorn/Vite directly for a disposable database.

## Team steps, in order

1. **Review local commits** and saved results before any push. Keep `.env`, databases, uploads, model weights and generated evaluation images out of version control. Push/deploy is a separate team action.
2. **Prepare local OCR** with the commands below. Expected `/healthz`: OCR model versions and SHA pins; scene/detectors remain `model_not_installed`. Fixture mode supports this local path without networking.
3. **Build and smoke-test the container**, then deploy it to the team's own HTTPS host using [service instructions](../../apps/vision/README.md). Docker execution was unavailable here; do not claim this check passed. Wake the service before the demo and run a real application upload after the health check.
4. **Configure the main API** with the environment table below. Deploying inference alone does not supply durable uploads or a durable database. Root Vercel configuration still targets the existing upstream API; review its actual backend target before publishing a new web build.
5. **Prepare the pending scene model**: review/download the exact MIT-licensed LAION ViT-B/32 checkpoint referenced by `export_scene.py`, record its actual SHA256, install `requirements-ml.txt` in a separate Python 3.12 environment and run the export command below. No download, export success or scene accuracy is claimed yet. Validate preprocessing/native/ONNX parity on non-uniform rectangular images, then evaluate the fixed scene taxonomy on held-out team images before enabling it.
6. **Train/evaluate detectors on the team's GPU** using [the exact converter, training, prediction and evaluation commands](../../ml/detectors/README.md). First obtain licensed exports and inspect raw TRODO annotations. No automatic account-gated download exists. Save real evaluation JSON, actual weight hashes and class gates; keep weights outside Git. No EV lamp activates from an unevaluated manifest.
7. **Collect real validation data** with [the labelling guide](../../data/vision-eval/real/README.md). Split by vehicle/capture session. Run `.venv/bin/python scripts/ml/eval_vision.py --provider inprocess --dataset real` and record real separately from synthetic. Obtain real dealer reading outcomes before proposing any change from the deterministic decision method; current shadow bands undercover in synthetic tests.
8. **Rebuild ledger summaries and rerun checks** after replacing evaluation files. Perform physical-phone, screen-reader and target-host acceptance. No production identity or enterprise assurance is implied by local demo roles.

### OCR and checks

```sh
.venv/bin/pip install -r apps/vision/requirements.txt
.venv/bin/python scripts/ml/prepare_ocr.py
.venv/bin/python -m pytest apps/vision/tests -q -m vision
.venv/bin/python scripts/ml/make_vision_eval.py --n 300 --seed 7
.venv/bin/python scripts/ml/eval_vision.py --provider inprocess
.venv/bin/python scripts/ml/build_ledger.py
.venv/bin/ruff check apps/api scripts apps/vision ml
.venv/bin/ruff format --check apps/api scripts apps/vision ml
.venv/bin/python -m pytest apps/api/tests -q
npm run format:check
npm run typecheck
npm run build
VISION_PROVIDER=inprocess npm run test:e2e
```

Expected outputs: new actual evaluation JSON under `docs/ml`, prepared local OCR files under ignored `apps/vision/models`, disposable browser checks. Do not compare synthetic metrics as real-photo accuracy. Existing evaluated JSON identifies the machine/provider and split.

### Offline models

```sh
# Separate Python 3.12 environment; dependencies require network on first install.
python3.12 -m venv .venv-ml
.venv-ml/bin/pip install -r requirements-ml.txt
.venv-ml/bin/python scripts/ml/export_scene.py --checkpoint /PATH/TO/REVIEWED_CHECKPOINT --sha256 ACTUAL_CHECKPOINT_SHA256
.venv-ml/bin/python scripts/ml/build_cohort_table.py
.venv-ml/bin/python scripts/ml/backtest_health.py --n 2000 --seed 11
.venv/bin/python scripts/ml/build_ledger.py
```

The full scene/toolchain requirements have not been installed together here. The actual executed BLAST environment is saved in `cohort-environment.json`; use it when reproducing those results. Climate CSVs and profiles are already attributed and committed, so cohort simulation itself needs no weather fetch. New weather retrieval explicitly requires `DATA_MODE=live` and `scripts/ml/fetch_cohort_inputs.py`.

### Hosted main API variables

| Variable | Value / purpose |
| --- | --- |
| VISION_PROVIDER | `service` for explicit team-hosted inference; `auto` for the documented fallback chain |
| VISION_SERVICE_URL | Team-owned HTTPS base URL; blank disables remote inference |
| VISION_SERVICE_SECRET | Same private random value on both services, at least 32 characters |
| VISION_TIMEOUT_S | `20` by default |
| DATA_MODE | `live` is required for remote service calls; fixture makes zero network calls |
| SESSION_SECRET | Private random stable value, at least 32 characters |
| DATABASE_URL / UPLOAD_ROOT | Durable hosted database / persistent mounted upload directory |
| PUBLIC_BASE_URL / ALLOWED_ORIGINS | Actual application URL and exact approved browser origins |
| COOKIE_SECURE | `true` for HTTPS hosting |
| ML_SHADOW_ENABLED / COHORT_ENABLED / COHORT_COLD_START_CONTEXT | Staff context toggles, default `true`; never pricing toggles |
| IMAGE_MATCH_MAX_DISTANCE | `6` by default, illustrative review threshold |

Keep secrets off `VITE_` variables. Localhost report QR codes work only on the host computer. Serve the app at an approved reachable HTTPS URL for a phone demonstration. Demo login remains explicitly demo access; production authentication is separate work.
