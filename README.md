# VoltVault · Tek-Qubit concept

A working local dealership application: service capture → pack-aware evidence Timeline → appraised offer → dealer-issued buyer report. Independent hackathon concept; no Tekion endorsement, certification, or private-system integration.

## Remaining usable life

The appraisal and buyer report also project how long the pack is expected to stay above **80% and 70% illustrative capacity references**, with a mileage range from the observed annual mileage. The projection uses only the gated capacity trend — at least three comparable reading dates spanning six months, with no evidence conflicts — and says "insufficient evidence" rather than extrapolating when the gate is not met. A dealer-only 90% pricing reference appears solely in the manager appraisal, never in the buyer report or PDF. It is an illustrative estimate, not a failure prediction or warranty determination.

## Setup and start

Python 3.13 and Node 22 are the tested versions.

```sh
python3 -m venv .venv
.venv/bin/pip install -r apps/api/requirements.lock
npm ci
./scripts/start.sh
```

Open **http://localhost:5173** and choose a seeded manager, technician or sales session. The backend validates the selected role. API documentation: http://localhost:8000/docs.

SQLite records persist in `data/battery.db`; server-managed images persist in `data/uploads`. Migrations preserve existing records. The 27-vehicle synthetic inventory includes two additive warranty examples and one watermarked VIN-capture scenario. No destructive reset occurs on startup.

`scripts/start.sh` loads the shell-compatible local `.env` automatically. Existing exported variables can also configure direct API startup. To use the example:

```sh
cp .env.example .env
./scripts/start.sh
```

The demo clock defaults to Nov 16, 2026. Change `ASSESSMENT_DATE` before creating fresh demo records. Normal mode uses the actual date. `DEMO_MODE=false` disables the local demo login; production authentication is outside this hackathon build.

## VoltVault Intelligence

**AI proposes. Evidence decides. A person confirms.** Photo fields, scan-log candidates and integrity flags feed the existing human review flow. The decision method remains `interval-v1`. Bayesian shadow estimates and physics scenarios are private context, never price inputs or buyer report values.

- Photo overlay with explicit field use, health/charge separation, editable review and persistent provenance.
- Reused-image, camera-date and VIN checks; cross-vehicle image reuse requires a manager's reason.
- Bounded CSV scan-log import, with manual mapping and no automatic confirmation.
- Staff model ledger, saved synthetic evaluations, manager assist counts and buyer-safe capture labels.

See [current acceptance and gaps](docs/prd-addendum-intelligence.md), [executed results](docs/ml/RESULTS.md), [five-minute demo](docs/demo-script.md) and [deployment handoff](docs/ml/HANDOFF.md). Original M1 OpenCLIP and M5 RF-DETR artifacts remain uninstalled; the owner-approved synthetic CPU alternative is available below. Real-photo/dealer calibration and Linux/container acceptance remain pending. No new hosted version has been deployed by this build.

### CPU-only synthetic prototype (no GPU or external dataset)

The owner-approved prototype replaces pending real-data scene/detector training with original synthetic drawings and actual CPU-trained ridge classifiers. This is an experimental alternative, **not an RF-DETR or OpenCLIP training claim**. It is off by default. Region locations use color/brightness contours; learned classifiers label the proposals. No model confirms evidence or changes an offer.

```sh
.venv/bin/pip install -r apps/vision/requirements.txt
.venv/bin/python scripts/ml/prepare_ocr.py
.venv/bin/python scripts/ml/build_synthetic_prototype.py --n 840 --test-n 280 --seed 23 --ocr-limit 20
.venv/bin/python scripts/ml/build_ledger.py
./scripts/start.sh --synthetic-prototype
```

No network calls occur in generation/training/inference once the dependencies and bundled OCR models are installed. The flag overrides `.env` for this launch only; ordinary startup keeps the configured default. Generated training images and learned weights stay outside Git. Seven watermarked example scenes are under `data/seed/prototype/`. Scene, odometer and three conventional lamp tasks carry **Synthetic-trained prototype** labels in capture and the ledger. No EV-specific lamp is enabled.

[Actual evaluation](docs/ml/synthetic-prototype-eval.json): 840 training drawings, 280 held-out drawings, plus 800 training glyph crops; scene accuracy 99.64%, four-class region mAP50 89.11%, odometer exact-match 45% on 20 images, SOC false-health 0/40. Train/test use different seeded draws of the same renderer. These results do not establish real-photo performance. Odometer entry must be checked manually. See [prototype model card](docs/ml/model-cards/synthetic-cpu-prototype.md).

### Photo capture

Manual entry always works. For local CPU OCR on Linux/macOS, install the separate service dependencies into the local development environment, then prepare the bundled hash-checked weights:

```sh
.venv/bin/pip install -r apps/vision/requirements.txt
.venv/bin/python scripts/ml/prepare_ocr.py
```

Set `VISION_PROVIDER=inprocess` in local `.env` and restart `./scripts/start.sh`. These heavy packages are intentionally absent from the main API's deploy requirements. No paid credential is needed. For hosted inference, run the separate [vision service](apps/vision/README.md); the browser never contacts it directly.

`auto` tries the configured team service, local inprocess OCR, native Apple Vision, Tesseract, then unavailable. Explicit providers do not silently switch. `DATA_MODE=fixture` disables remote calls even if a service URL exists. Manual review remains usable with every provider unavailable. Local macOS alternative: `./scripts/build-ocr.sh`; Tesseract alternative: set `TESSERACT_BIN` to its installed absolute path.

`data/seed/sample-health.png` and `sample-charge.png` are visibly synthetic diagnostic examples. Health proposes 92%; charge stays ambiguous. Fields remain proposals until a person confirms. CPU inference was executed locally; container deployment and real-camera accuracy have not been evaluated.

## Verification

```sh
.venv/bin/pip install -r apps/api/requirements-dev.txt
.venv/bin/ruff check apps/api scripts apps/vision ml
.venv/bin/ruff format --check apps/api scripts apps/vision ml
npm run format:check
npm run typecheck
.venv/bin/python -m pytest apps/api/tests -q
npm run build
npx playwright install chromium
npm run test:e2e
```

Browser tests start their own backend and frontend on ports 8001/5175 with a disposable database. They do not mutate the working demo. Set `PLAYWRIGHT_CHROMIUM_EXECUTABLE` only to use an existing Chromium binary. The OCR test requires one configured local OCR provider. Screenshots and a sample PDF are saved in `docs/`. The suite includes axe WCAG A/AA checks at desktop/mobile widths; automated scans do not establish full accessibility conformance. See `docs/accessibility-results.json` for violations and checks requiring manual inspection.

On macOS, after browser tests:

```sh
.venv/bin/python scripts/verify_pdf.py
```

This renders every PDF page, compares displayed values with the captured public snapshot, and decodes the exact-version QR. Generated QA QR URLs use the disposable test server; create a report in the working app for an ongoing demonstration.

Explicit development reset (stop the working backend first):

```sh
.venv/bin/python -m scripts.reset --confirm-demo-reset
```

This deletes demo records/tokens and reseeds demo vehicles. Do not run it to install the Intelligence update. Image files are retained.

## Public data and reports

`DATA_MODE=fixture` makes no external calls and is labeled explicitly. `DATA_MODE=live` enables server-side vPIC identity, model-level recall and EPA variant lookups from each vehicle's Sources tab. Timeouts, bounded retries, persistent cache fallback, response validation and retrieval timestamps are implemented. Live reads now pass for all three providers. The smoke check found eight EPA variants, checked a full record against its menu, and verified cache fallback using a simulated outage against the real retrieved payloads. The vPIC documentation example is partial and explicitly requires review; synthetic inventory VINs are not verified. Run `.venv/bin/python -m scripts.smoke_public` to repeat in a temporary database; results are saved in `docs/public-smoke.json`.

Managers explicitly resolve identity or select an EPA trim/drive/battery option. Original EPA-rated range never changes health. Active warranty rules cover **US 2023 Ford Mustang Mach-E and Chevrolet Bolt EV/EUV**. The reviewed Hyundai Ioniq 5 document remains provisional because capacity/transfer language needs clarification. Unsupported years remain unknown. See [source review](docs/warranty-source-review.md).

`PUBLIC_BASE_URL` determines QR links. A localhost URL works only on the host computer, not another phone. LAN/reverse-proxy access requires deliberate binding/origin configuration. No external deployment or messaging is performed.

Reports use immutable sanitized snapshots, opaque tokens, expiry and revocation. Sales responses exclude internal offer data and private evidence. Report snapshots exclude customer records, technician identities, notes, attachments and internal pricing. New readings do not rewrite accepted offers or published versions.

## Optional PostgreSQL

Both SQLite and PostgreSQL were exercised against the API/domain/concurrency suite. Optional local service:

```sh
.venv/bin/pip install -r apps/api/requirements-postgres.txt
docker compose up -d db
DATABASE_URL='postgresql+psycopg://battery:local-demo-only@localhost:5432/battery_timeline' ./scripts/start.sh
```

PostgreSQL mutation transactions use an application advisory lock; SQLite uses BEGIN IMMEDIATE. Idempotency, decision versions and multiprocess public counters are tested on both. The database suite creates a unique schema and drops only that test schema:

```sh
TEST_DATABASE_URL='postgresql+psycopg://battery:local-demo-only@localhost:5432/battery_timeline' .venv/bin/python -m pytest apps/api/tests -q
```

The database role needs CREATE SCHEMA permission. Tests never use the working DATABASE_URL implicitly. Verification here used an isolated PostgreSQL 18.6 binary because Docker was unavailable; the supplied PostgreSQL 17 Compose image has not been started here.

## Handoff

See [build status](docs/build-status.md), [acceptance follow-up](docs/remaining-5-percent.md), [four-minute demo](docs/demo-script.md), [methodology](docs/methodology.md), and [integration boundaries](docs/integration-boundaries.md). Persistence uses explicitly migrated SQLAlchemy JSON aggregates plus typed contracts and indexed token/rate-limit tables; it is not a fully normalized relational domain model. The interface uses scoped CSS rather than Tailwind. The build is a hackathon concept, not a production certification claim.

## Additional acceptance checks

A clean dependency install can be reproduced without touching working records:

```sh
.venv/bin/python scripts/verify_clean_install.py
```

This copies source into a temporary directory, creates a new Python environment, installs both lockfiles, runs backend tests/lint and builds the frontend. It needs download access. The completed same-machine result is in `docs/clean-install.json`; it is not a second-machine test.

The touch capture-to-report journey also runs in WebKit:

```sh
npx playwright install webkit
PLAYWRIGHT_BROWSER=webkit npm run test:e2e -- tests/mobile-browser.spec.ts
```

This is mobile browser emulation, not a physical phone/keyboard test.

For an actual phone on the same trusted LAN, stop the local preview first and replace the placeholder with the computer's LAN address:

```sh
WEB_HOST=0.0.0.0 PUBLIC_BASE_URL=http://YOUR_LAN_IP:5173 ./scripts/start.sh
```

The API remains on loopback and Vite proxies its requests. Open the same URL on the phone; publish a new report so its QR uses the reachable base URL. This exposes the explicitly labeled demo role login to that LAN. Defaults remain loopback-only. Do not reuse test-server QR artifacts for the demonstration.

## Updated upstream baseline — Nov 28, 2026

This workspace imports [itsvamz/VoltVault-Tekion](https://github.com/itsvamz/VoltVault-Tekion) at `75ef2d140d42151a84a256ded357cbf21ed8485c`. It adds the forest/cream VoltVault landing page, role dashboards, acquisition-intake baseline flow and conditional capacity-reference projections. Local integration corrections and verification are documented in [upstream sync](docs/upstream-sync.md). Existing database/upload files were retained; do not run reset to upgrade.

The root Vercel configuration is **frontend-only**: `/api/*` proxies to the existing upstream backend URL. Local Vite uses the local backend instead. Deploying this repository does not provision a database, upload storage or a backend. Review that backend destination and configure `PUBLIC_BASE_URL`, `COOKIE_SECURE=true`, an explicit private `SESSION_SECRET` of at least 32 characters, exact `ALLOWED_ORIGINS` if needed, durable PostgreSQL and durable upload storage before hosting a separate backend. The automatic serverless `/tmp` database fallback was removed to prevent loss of confirmed records. A Vercel function without durable filesystem storage needs an object-store adapter before photo capture can be hosted reliably. No deployment was performed during this synchronization.

Local demo sessions use a random process key when `SESSION_SECRET` is blank and require sign-in again after a backend restart. Configure a private persistent key for multiple workers. Signing keys are server-only; never use a `VITE_` variable for a secret. Logout clears the browser cookie; signed tokens remain valid until their eight-hour expiry (server-side token revocation is not implemented).

### Current editable Word PRD

[Download/open the current VoltVault PRD](docs/VoltVault-PRD.docx). This Nov 28 edition has 50 sections covering the as-built product, problem statement, company/hackathon context, screenshots, workflows, calculations, architecture, verification and gaps. [Editable source](docs/VoltVault-PRD.md) and [document verification](docs/voltvault-prd-verification.json) are included. Section numbers do not promise a fixed Word page count.

To regenerate the Word file without adding document dependencies to the application:

```sh
.venv/bin/pip install --target /private/tmp/voltvault-docx-tools python-docx==1.2.0
PYTHONPATH=/private/tmp/voltvault-docx-tools .venv/bin/python scripts/build_voltvault_prd.py
```

### Earlier detailed PRD

The [50-page PDF](docs/Battery-Timeline-PRD.pdf) and [editable PRD](docs/Battery-Timeline-PRD.md) are preserved. They describe baseline `2ab252f`, before this upstream update; they are historical documentation, not an up-to-date specification of the new dashboards or projections. Rebuild with `.venv/bin/python scripts/build_prd.py` only when intentionally regenerating the document.

## VoltLens capture (Intelligence M1)

Photo analysis now saves a dealer-scoped proposal run and shows detected fields with image locations when the OCR provider supplies them. A person still confirms through the existing reading form. Charge stays charge/ambiguous; analysis never changes an appraisal or report. Native text-only OCR shows the same field list without invented boxes.

```sh
.venv/bin/pip install -r apps/vision/requirements.txt
.venv/bin/python scripts/ml/prepare_ocr.py
VISION_PROVIDER=inprocess ./scripts/start.sh
```

The main API dependency files remain light. For team-hosted Docker inference, exact HMAC configuration and host instructions, see [vision service README](apps/vision/README.md). `DATA_MODE=fixture` disables remote vision calls; local OCR still works. Every provider unavailable leaves manual capture usable. Optional scene/detector weights are explicitly not installed.

Run the offline synthetic evaluation with `scripts/ml/make_vision_eval.py --n 300 --seed 7` and `scripts/ml/eval_vision.py --provider inprocess` using `.venv/bin/python`. The generated image set is ignored; only ten small watermarked fixtures are retained. Scores live in [vision-eval.json](docs/ml/vision-eval.json); they do not establish real-photo accuracy. [Progress](docs/ml/PROGRESS.md) records exact completed and outstanding milestones.

### Shadow health tracker

`ML_SHADOW_ENABLED=true` (default) adds a staff-only Bayesian comparison to vehicle evidence and stores it with new manager decisions. Interval-v1 remains authoritative for pricing and buyer reports. No paid provider or heavy runtime dependency is used.

Reproduce the executed synthetic backtest (CPU):

```sh
.venv/bin/pip install matplotlib==3.10.7
.venv/bin/python scripts/ml/backtest_health.py --n 2000 --seed 11
```

Outputs: docs/ml/backtest.json, docs/ml/backtest.png and the compact runtime summary apps/api/app/ml/artifacts/backtest_summary.json. Offline model-building requirements remain separate in requirements-ml.txt; do not add them to the API deployment. The synthetic study is not real-world calibration. See docs/methodology.md for priors, robust updates and the real-data promotion gate.

### Offline cohort context (M4)

The committed compact cohort table is already generated; runtime requires no scientific packages or network. Manager/technician context is controlled by `COHORT_ENABLED` and `COHORT_COLD_START_CONTEXT` (default true). It never supplies health or prices. Every current chemistry mapping is an unverified proxy.

To reproduce on a networked Python 3.12 machine:

```sh
python3.12 -m venv .venv-ml
.venv-ml/bin/pip install BLAST-Lite==1.1.3 setuptools==75.6.0 numpy==1.26.4 pandas==2.3.3 scipy==1.17.1
DATA_MODE=live .venv/bin/python scripts/ml/fetch_cohort_inputs.py
.venv-ml/bin/python scripts/ml/build_cohort_table.py
.venv/bin/python scripts/ml/backtest_health.py --n 2000 --seed 11
```

The fetch script reuses hash-checked committed inputs. Fixture mode makes no calls. Backtest plotting requires the offline Matplotlib pin from `requirements-ml.txt`; do not add it to API deployment requirements. `--generator parametric` selects the original synthetic generator; the default selects the cohort artifact when present. See `docs/ml/RESULTS.md` for measured outputs and limits.

### Scan-tool CSV capture (M6)

Open a vehicle's service capture and choose **Import scan-tool log**. Upload a UTF-8 CSV (5 MB / 200,000 rows maximum), review the named preset or map columns, then choose **Use as draft values**. This only fills the editable form; **Confirm and add to Timeline** remains required. `data/seed/logs/` contains labelled synthetic examples.

Unknown units/dates are not invented. A SOC/charge column cannot become health. Partial charge-session energy remains SOC-derived context because no reviewed EPA-variant capacity references are configured. The original CSV and proposal are private, persisted and dealer-scoped. No external OBD, EVNotify or EV-diagnostic connection is claimed. See `docs/ml/model-cards/scan-log-parser.md` for rules and unsupported formats.
