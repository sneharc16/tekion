# VoltVault integration audit · December 9, 2026

The product baseline is [itsvamz/VoltVault-Tekion at 4324ca8](https://github.com/itsvamz/VoltVault-Tekion/tree/4324ca8). The local evidence and Council work came from commit `714e390`. The reference tree has 151 tracked paths. All are present in the integrated checkout. All 40 files under `apps/web` match the reference byte for byte, including assets and styles. The package lock and same-origin routing configuration come from the reference. The prior staff interface and its browser tests remain available on `feature/voltvault-council`.

## Feature disposition

| Area | Integrated behavior | Verification |
|---|---|---|
| Dashboard, inventory, capture and reports | Reference navigation, layouts, charts, assistant shell, filters and exports. Confirmed readings continue through persisted appraisal and buyer report publication. | Chromium capture-to-report journey, PDF response, mobile capture, role and automated accessibility checks. |
| Forecast, circularity and sources | Reference Bayesian forecast, next-test queue, supply scenarios and published-data comparison. The case with no measurements has a separate prior-only forecast and insufficient vehicle evidence in its assessment. | Forecast, circularity and validation tests. Browser planner and sources/settings smoke test. |
| Appraisals and DMS | Reference forecast-based policy, dealer sales calibration, inventory and deal CSV imports, local appraisal outbox. Manager decisions use the reference pricing. | Pricing, calibration, role, import and outbox tests. Live APC delivery requires partner access and has not been exercised. |
| Reading capture and integrity | The reference photo capture uses the existing extraction route with VoltLens. Draft and confirmation check the pack, VIN, duplicates and image reuse. Staff still confirm every reading. | Photo OCR and SOC browser journey, backend integrity and confirmation tests. The reference interface has no dedicated reused-image manager override form. |
| Intelligence additions | Detailed OCR boxes, scan-log ingestion, model ledger, shadow estimates and cohort context remain available through authenticated staff endpoints. They do not add screens to the reference navigation. | Python domain, role and API suites. See [Intelligence results](ml/RESULTS.md). |
| Council | Manager vehicle details carry advisory review and reading trials. Council offer facts and hypothetical readings use the reference appraisal calculation. The flat-policy test-cost estimate is suppressed when the offer uses forecast pricing. | Golden engine and Council suites, plus an integration assertion that Council and the vehicle recommendation use the same offer interval. [Council evaluation scope](council/RESULTS.md). |
| Storage, access and reports | Dealer scoping, exact origins, private session signing and the public report allowlist carry forward. New private JPEGs and metadata commit in the same database transaction. The public report exposes only reviewed disclosure fields. | Privacy, reliability and immutable snapshot tests. Separate API processes retrieved the photo and ran local OCR against shared SQLite and PostgreSQL. |

For staff-only tools, sign in locally first. The manager vehicle response at `GET /api/vehicles/{id}` includes `council_review`, `council_trials`, `shadow` and `cohort` where applicable. The model ledger is at `GET /api/models`. The scan importer is at `POST /api/vehicles/{id}/scan-logs`. Use the local FastAPI docs for the request schemas.

## Verification

- Python API and vision suites passed 338 tests in the SQLite run. A second API suite run against disposable PostgreSQL 18.6 passed 333 tests, including the frozen engine snapshot. One Starlette/AnyIO deprecation warning.
- All 11 Chromium journeys passed, including the reference planner/settings check, mobile workflow and accessibility scans. No browser tests skipped.
- Ruff lint and format, TypeScript and the Vite production build passed. The build reported a large optional browser-model chunk. Node 22.17 emitted an engine warning for ZXing, which requires Node 24 or newer.
- Frontend Prettier check reports style differences in 12 files inherited from the reference. The checkout preserves the exact frontend bytes. Run `npm run format:check` to reproduce.
- The deployment entry point served health and the 29-vehicle seeded inventory locally. Hosted-mode startup on local PostgreSQL also served a private JPEG with no upload directory configured. Hosted cold starts, physical-device microphone/camera input, model downloads, managed PostgreSQL infrastructure and real partner traffic were outside this verification.

## Release boundary

This branch can be demonstrated locally. Deployment remains a separate step. The serverless function needs a private `SESSION_SECRET` of at least 32 characters, durable PostgreSQL, and the public origin. Migration 004 stores private JPEGs alongside evidence metadata in the database. OCR uses a temporary file only while processing a request. On the original installation, `.venv/bin/python -m scripts.migrate_uploads` copies legacy photos into the database and reports any missing originals. Fixture mode keeps partner deliveries in the local outbox. Hosted model calls are disabled under the project rules; local help, browser capture and staff evidence analysis are available.

Remaining evaluation work includes the larger Council casebook, synthetic appraisal-regret comparison, and real-dealer outcomes. Production authentication, hosting credentials, partner approval, and validation of buyer-facing claims are separate from the verified prototype workflows.


### Hosting configuration check

Set `DATABASE_URL` on the host to the managed PostgreSQL connection string, including the provider's TLS parameters. The API accepts `postgres://`, `postgresql://` and `postgresql+psycopg://` with the bundled psycopg driver. Set `PUBLIC_BASE_URL` to the exact public HTTPS origin used by buyers and `SESSION_SECRET` to a private random value of at least 32 characters. Hosted staff cookies use Secure automatically.

The hosted entry point was exercised locally with a disposable PostgreSQL 18.6 database, a `postgres://` connection and an HTTPS test origin. A manager published a synthetic report. An anonymous client retrieved the snapshot, QR image and PDF. Both the web QR and the printed PDF QR decoded to the exact public URL for that version. The SQLite and vision suites passed 348 tests. All 11 Chromium journeys passed. Ruff, typecheck and the production build passed; frontend formatting continues to flag the 12 inherited reference files.

### December 10 worklist update

The frontend equality recorded above applies to the December 9 integration checkpoint. The current local build opens a role-specific operational worklist for managers and technicians. Managers can see when a saved appraisal has newer evidence. Sales enters the report register. The worklist browser test covers filtering, a search with no matches, recovery, and opening the matching service visit.
