# Current checkpoint — synthetic Intelligence prototype, Dec 2, 2026

Intelligence is complete for the owner-approved synthetic prototype scope. Actual CPU training/evaluation and opt-in capture/ledger integration are tested. **212 backend,5 vision,18 browser checks pass**, with no browser skips. See [prototype results](ml/synthetic-prototype-checks.json) and [measured metrics](ml/synthetic-prototype-eval.json). Odometer exact match is only45% on20 synthetic images; manual verification remains necessary.

Run `./scripts/start.sh --synthetic-prototype` after README's local model-build commands. Ordinary `./scripts/start.sh` keeps prototype models off unless explicitly configured. No GPU, external image dataset, paid key, push or deployment is required/performed. Working data remains preserved.

Next: authorized Council C0–C8 then C10, on its own local branch. All10 required Council milestones remain at this checkpoint; optional local LLM C9 and Intelligence M9 are untouched. Real-photo/dealer calibration and actual OpenCLIP/RF-DETR training remain deferred, not validated.

---

# Current build — Intelligence M8, Nov 30, 2026

The capture → confirmed Timeline → appraisal → privacy-safe report workflow is runnable. Intelligence adds actual CPU OCR/overlay, integrity review, private shadow/cohort context, scan-log proposals, a model ledger and capture-method disclosure. Local branch: `feature/voltvault-intelligence`; no push or deployment.

**Status:** seven required milestones implemented (M0, M2, M3, M4, M6, M7, M8); M1 and M5 partial. Scene artifacts, real-photo/container acceptance and detector datasets/training/evaluation remain. Optional M9 is not started. This is not a percentage claim of production or scientific readiness.

**Checks:** 208 backend tests (original baseline 57), 4 vision tests, 17 Chromium journeys with no skips. Lint/format/type/build checks and responsive review are recorded in [M8 results](ml/m8-checks.json). M7 web/PDF snapshot and exact-version QR checks remain unchanged. Shadow intervals undercover in synthetic tests and remain private context.

Run `./scripts/start.sh`; open http://localhost:5173. Working records/uploads are preserved. Configure optional OCR using README; manual entry needs no model or paid key.

- [As-built Intelligence PRD addendum](prd-addendum-intelligence.md)
- [Exact continuation and model/data gaps](ml/PROGRESS.md)
- [Local/deployment/team commands](ml/HANDOFF.md)
- [Measured results and limitations](ml/RESULTS.md)
- [Five-minute demo](demo-script.md)

Next concrete task: pending scene export/parity; then team-photo evaluation and licensed detector training. The existing Word/PDF PRD documents the pre-Intelligence baseline; read the addendum alongside it.

---

# Historical checkpoints (not current completion claims)

# VoltVault — upstream update complete

Updated Nov 28, 2026. **This synchronization task is 100% complete; no import/verification work remains.** This is not a percentage claim about production readiness or every requirement in the original brief.

## Current baseline

Imported `itsvamz/VoltVault-Tekion` main at `75ef2d140d42151a84a256ded357cbf21ed8485c`, including the VoltVault landing page, role dashboards, acquisition intake, illustrative capacity-reference scenarios, branding assets and deployment configuration. [Sync details](upstream-sync.md) document the complete file manifest and deliberate integration corrections. No push or deployment was performed; `origin` remains `sneharc16/tekion` and changes remain in the working tree.

Preserved local `.env`, data/uploads, working SQLite records, PRD Markdown/PDF and its generator. Compatibility was checked against an isolated copy: all 412 records unchanged on startup, 26 vehicles and existing reports readable. The earlier PRD is byte-for-byte unchanged and documents baseline `2ab252f`, not the newly imported product additions.

## Current Word PRD — Nov 28, 2026

Documentation task complete: `docs/VoltVault-PRD.docx` and its editable source cover the current build in 50 sections, with linked contents, requirements tables and four actual interface captures. The historical Battery Timeline PRD is unchanged. `scripts/build_voltvault_prd.py` regenerates the file using isolated python-docx 1.2.0 dependencies. ZIP/XML, contents targets, embedded images, current-baseline text and text extraction were checked. Microsoft Word/LibreOffice is not installed, so Word-rendered pagination/print layout is not claimed. No application changes, new application test run, push or deployment were performed for this documentation task. Remaining product work is listed in sections 46–47 of the PRD.

## Verification actually run

- **57 backend tests passed** on isolated SQLite (final run: 5.03 seconds); covers imported intake/life cases and added session/origin/privacy regressions. One Starlette/anyio deprecation warning remains.
- **11 Chromium browser journeys passed** in the final full run (30.6 seconds). Covers the service → appraisal → report/PDF loop, actual Apple Vision OCR and SOC rejection, role privacy, recovery, governance, plus new landing/dashboard/intake coverage at 1440/768/390 px.
- **1 WebKit touch journey passed** (9.0-second run) during integration, before the final dashboard-table/ARIA-only fixes. No physical iPhone test is claimed.
- Seven-screen axe scans have zero enabled-rule violations in the final run. Incomplete chart contrast/link checks remain listed in `accessibility-results.json`; this is not full WCAG certification.
- TypeScript, production Vite build, Prettier, Ruff lint/format and `git diff --check` passed. No dependencies were added; existing locks match upstream.
- Actual desktop/mobile/tablet screenshots inspected, including the new landing page, dashboard, capture and vehicle workspace. Fixed animation-empty charts, narrow tables, summary stacking, appraisal inputs and navigation accessibility issues found during this review.
- Basic two-page PDF verification passed against the captured snapshot, including exact-version QR, reading values, privacy and warranty pagination. A separate two-page strong-evidence projection PDF was rendered and inspected; all four readings, reference labels and QR match its snapshot. Corrected Python/JavaScript half-value year rounding so the PDF and web agree. See `voltvault-projection-verification.json`.
- Initial imported lint errors and a subsequent missing pie-segment accessible label were fixed and the affected checks rerun successfully. One sandbox-denied browser/PDF invocation was rerun with approved access.

## Run locally

```sh
./scripts/start.sh
```

Open http://localhost:5173. The script loads local `.env`; API docs are at http://localhost:8000/docs. Local blank `SESSION_SECRET` generates a process key, so sign in again after backend restart. The existing database is retained; do not run the reset command to upgrade. See README for first installation and exact optional environment configuration.

## Next discussion

No new feature work was started beyond integration repairs. Decide what to add next and whether the inherited dashboard-first entry and long-horizon capacity-reference scenarios should remain. Production identity, durable hosted storage, manufacturer clarification, and physical-device/screen-reader acceptance remain separate follow-up work. The current Word PRD now documents this baseline; the historical PDF is retained. Hosted backend/Vercel state was not changed or certified. PostgreSQL/Docker/live external-data probes were not repeated for this import.

---

# Historical upstream build notes (before synchronization)

The following notes were supplied by upstream and describe earlier runs; the results above are the checks performed for this local update.

# Battery Timeline — resumed build, approximately 99% complete

Updated Nov 17, 2026. This is an engineering progress estimate, not a validation or certification score. The user lifted the earlier 95% stop after their usage reset. The core capture → Timeline → appraisal → buyer report workflow is implemented and persistent.

## Latest build — remaining usable life and a complete workspace

- Added the missing half of the trade-in problem: a deterministic, evidence-gated **remaining usable life** projection. It reuses the same trend gate as the health estimate (≥3 comparable reading dates over 183 days, no conflicts), projects the 80% retail-confidence and 70% warranty-floor crossings from both interval bounds, converts them to miles using observed annual mileage, and reports "insufficient evidence" instead of extrapolating when the gate fails. The dealer 90% pricing reference is manager-only; the buyer report, public API and PDF carry only 80/70 and no valuation data. The projection is stored inside the immutable report snapshot.
- Rendered the projection in the vehicle workspace (with a plain-language rationale), the appraisal desk, the buyer web report and the PDF, backed by 8 new domain/privacy/immutability tests.
- Completed the workspace stylesheet: the queue, dashboard, vehicle workspace, capture, appraisal, sources, reports, preview and public report previously rendered largely unstyled (95 class names had no rules). All screens now use the existing forest/cream/mint tokens, with a fixed mobile dock and capture confirm bar, report paper, and a summary panel that shows the evidence basis rather than empty space.
- Fixed the session-expiry journey: an expired staff session now returns to the sign-in panel and back to the interrupted capture with its draft restored, instead of dropping to the marketing page; role switching starts from a clean cache so no previous role's data can be shown.
- Verification: **47 backend tests**, **10 Chromium browser journeys** including the real Apple Vision photo-extraction path, the WebKit touch journey, axe scans with **zero violations on seven screens**, Ruff, Prettier, TypeScript and production build. The regenerated report passes `scripts/verify_pdf.py` (snapshot values, exact-version QR, no internal valuation labels). The checked-in sample report deliberately uses the limited-evidence vehicle, so it shows the "insufficient evidence" state; the projected strong-evidence case is visible in `warranty-desktop.png` and `sources-desktop.png`. The report's QR, link and integrity block now stays together, so the strong report is two pages instead of a nearly blank third page.

## Previous build — reference-led frontend refresh

The requested interface refresh is implemented. Overall completion remains approximately **99%**, with the human/environment acceptance work below comprising the remaining approximately **1%**. The three user-supplied desktop/mobile banking screenshots guided spacing, navigation and visual hierarchy; no banking content or third-party logos were added.

- Replaced the charcoal sidebar with a white workspace shell, emerald active navigation, subtle neutral surfaces and quieter rounded cards. Desktop queue filters and rows use the same theme.
- Added prominent teal health cards to the vehicle workspace and buyer web report, with observed readings and evidence limitations still distinct from estimates. Appraisal calculations and persisted records are unchanged.
- Added labeled fixed bottom navigation on phones, active states for nested routes, separate vehicle cards, visible field labels and full-width search above two useful filters. Capture confirmation clears the bottom navigation and safe area.
- Manual capture opens directly to review fields. A visible Upload photo option reveals the existing real upload/OCR flow; attached evidence survives navigation and stays visible for review. Increased mobile input text to 16 px to avoid focus zoom on common mobile browsers.
- Verified this revision with **10 Chromium browser tests passed**, **1 WebKit touch journey passed**, TypeScript/production build and Prettier. Seven-screen axe scans have zero enabled-rule violations. The first pass caught summary-card text contrast below 4.5:1; that was corrected and the full suite rerun successfully. Chart/occluded-content contrast remains inconclusive to automation, not a conformance claim.
- Inspected actual rendered screenshots at 1440, 768 and 390 px, including Chromium and WebKit phone capture. Fixed narrow mobile filters found in the screenshot review. Added browser checks for bottom-navigation routing, nested active state, default manual input and confirmation/nav non-overlap.

Review artifacts: `queue-desktop.png`, `detail-desktop.png`, `detail-tablet.png`, `queue-mobile.png`, `capture-viewport-chromium.png`, `capture-viewport-webkit.png`, `detail-viewport-chromium.png`, `report-mobile.png`. Earlier verification below describes preceding builds. No backend/domain code or PDF layout changed in this refresh; the browser journey still verifies the report/PDF handoff.

## Completed this build

- Added successful live-source verification, provider-specific recall spelling, EPA family/variant discovery and full-record matching. Partial vPIC decodes are shown for review rather than mislabeled as outage or verified identity. EPA subrequest source history is retained and visible. `docs/public-smoke.json` records live results, eight options and truthful cache fallback against those payloads.
- Added serialized PostgreSQL mutation transactions, isolated PostgreSQL test schemas, atomic multiprocess public rate counters and sanitized retryable database errors. Fixed the reserved `window` SQL column usage. No working records were reset.
- Added exact-year 2023 Chevrolet Bolt EV/EUV rules from a manufacturer-hosted booklet, with its 60% capacity threshold. Hyundai remains explicitly provisional. Known mileage/time headroom survives a missing input for the other limit. Unsupported jurisdictions/eligibility remain unknown.
- Added expiry recovery preserving capture drafts; retry after a lost confirmation response reuses the existing draft instead of submitting another observation. Upload/extraction/save operation labels now reflect the actual action. Legacy sessions without expiry fail closed.
- Added defensive date/value filtering to the plain-Python engine for malformed imported observations. Existing valid input behavior and immutable saved snapshots are preserved.
- Added axe accessibility scans across seven desktop/mobile screens. Fixed secondary-text contrast, supporting text smaller than 12 px, loading status semantics and navigation labels. Improved source/coverage explanations and refreshed final scope/methodology/integration documentation.

## Verification

- **37 tests passed on SQLite** and **37 on PostgreSQL 18.6**. Includes eight competing requests for confirmation/acceptance/publication, unique report versions, two drafts for the same observation, four-process rate counters, transaction rollback, expiry, partial warranty inputs and malformed imported readings.
- **Nine browser journeys passed** in the last complete run: real OCR/SOC, draft recovery, corrections, role privacy, policy/warranty edits, session recovery, keyboard source access, lost-response retry, full report/PDF handoff and automated accessibility scans. The final complete run passed all nine; the two affected browser checks (workflow and accessibility) passed again after the final PDF/tablet-link polish.
- Axe found zero violations among enabled WCAG A/AA checks on seven screens. Chart contrast checks remain inconclusive to the automated scanner; that is not full accessibility conformance. Desktop/mobile screenshots inspected. Final screenshot capture waits for loaded records. Loaded layouts at 390/768/1440 px were inspected; a direct appraisal shortcut now follows the battery summary on smaller screens.
- Ruff lint and format, Prettier format, TypeScript and production build passed. The final rebuild after loading labels and the tablet shortcut passed. One upstream Starlette/anyio TestClient deprecation warning remains; no large bundle warning.
- PDF verification passed for two rendered pages, matching snapshot values, exact-version QR and absent internal valuation labels. A final visual check found and fixed an orphaned warranty heading; verification now also checks that its text stays on the same page.
- Live public smoke passed: partial documentation VIN (review required), six model-level recall records, eight EPA variants, matching full-record probe and simulated outage cache fallback. Synthetic inventory VINs were not claimed as verified.

## Run

`./scripts/start.sh` → http://localhost:5173; API docs http://localhost:8000/docs. See README for first install, pinned dependencies, native OCR and optional PostgreSQL. Browser tests use disposable database/ports 8001/5175. PostgreSQL tests use a fresh schema through TEST_DATABASE_URL. All staff data and uploads remain durable in the working database.

No paid API credentials are required for the implemented path. macOS OCR uses the included compiled Apple Vision adapter; other platforms can configure Tesseract. Voice/assistant/test booking remain deferred. No external deployment or messaging occurred. The temporary PostgreSQL acceptance server was stopped after final checks; the working preview remains on ports 8000/5173.

## Remaining approximately 1%

See [acceptance follow-up](remaining-5-percent.md): actual-phone camera/keyboard, real screen-reader operation, second-machine setup and the optional Docker/Tesseract execution. Hyundai manufacturer clarification and broader OEM comparability remain honest unsupported areas, not silently filled with assumptions. The reviewed Ford/Chevrolet paths work. No Tekion/APC integration, production authentication or certification is claimed.

The source checkpoint is prepared for the configured GitHub repository, `sneharc16/tekion`, on `main`. Runtime databases, uploaded attachments, environment secrets, installed dependencies and compiled local OCR binaries are excluded from Git. The full original master brief is in the user conversation, not a repository file.

## Final artifact pass

- Full browser suite: 9 passed in 22.1 seconds on this machine with isolated local servers; this is test-run duration, not a product performance claim. Final targeted workflow/accessibility checks: 2 passed after PDF pagination and tablet action changes.
- Production build and TypeScript passed; Ruff and Prettier checks passed.
- Final PDF check includes snapshot values, exact QR URL, no internal valuation labels and warranty heading/body pagination. Both pages inspected.
- The previous 95% snapshot is preserved in build-history.md. Remaining human/environment acceptance is documented in remaining-5-percent.md.

## Continued acceptance pass

- Fresh installation succeeded in a disposable source copy on this macOS machine: new Python environment, pinned Python/dev packages, npm ci, lint, all 37 backend tests and production build. See clean-install.json and clean-install.log. This does not substitute for a different machine/OS.
- WebKit 27.2 touch emulation at 390×844 passed the manual capture → appraisal → report/QR journey and verified two separate pack-series curves. Source screenshots: report-touch-webkit.png and pack-touch-webkit.png. Real mobile keyboard/camera and screen-reader acceptance remain pending.
- Startup now supports optional WEB_HOST/WEB_PORT for deliberate trusted-LAN phone testing; default binding remains loopback. README documents matching PUBLIC_BASE_URL and explains demo-login visibility.

## Intelligence continuation — Nov 29, 2026
Branch feature/voltvault-intelligence. See docs/ml/PROGRESS.md for authoritative milestone state and docs/ml/RESULTS.md for measured results. M0 golden guardrails and M1 core OCR/overlay are locally committed. M2 image-integrity checks pass: 170 backend tests, 13 Chromium journeys. Next: M3 shared eligibility and shadow estimator. No push/deployment/reset. Local optional OCR: install apps/vision/requirements.txt, run scripts/ml/prepare_ocr.py, then VISION_PROVIDER=inprocess ./scripts/start.sh. Main API requirement files remain light and unchanged.

M3 complete: 176 backend tests, 14 Chromium journeys, real executed synthetic backtest. Next: M4 physics-informed context. Intelligence models remain outside prices and public buyer payloads.
