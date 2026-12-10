# VoltVault Intelligence progress

Updated Nov 29, 2026. Branch feature/voltvault-intelligence. No push, deployment, model upload or working-data reset.

## Milestone status
- M0: complete. 83 backend tests pass (57 original + 26 golden cases), all baseline frontend/lint/build checks pass, 11 Chromium journeys pass.
- M1: core capture slice complete; optional scene artifacts/export execution, real-photo calibration and Linux/container acceptance remain pending. 157 backend + 3 vision tests pass; 12 Chromium pass, 0 skipped.
- M2: complete. 170 backend tests pass; 13 Chromium pass, 0 skipped. Private image review and manager override inspected at 390px.
- M3: complete. 176 backend tests pass; 14 Chromium pass, 0 skipped; synthetic 2,000-trajectory backtest executed.
- M4: complete. 96 BLAST-Lite simulations, 183 backend tests, 15 Chromium journeys passed.
- M5: tooling/integration complete; real training/export/evaluation and raw TRODO conversion blocked on team data/GPU/archive inspection. 190 backend + 4 vision tests, 15 Chromium pass.
- M6: complete. 203 backend tests, 16 Chromium journeys passed; focused tab-recovery rerun passed.
- M7: complete. 208 backend tests, 17 Chromium journeys passed; manual/scan buyer PDF values, capture labels and QR verified.
- M8: next.
- M9: optional, not started.

## Baseline
57 original backend tests passed; Ruff lint/format, Prettier, TypeScript and Vite production build passed (baseline-checks.json). Chromium 11 passed, 0 skipped (baseline-browser.json); initial sandbox port binding failed, approved rerun passed. Native Apple Vision OCR is installed. No claim of Linux/GPU acceptance.

Golden JSON first commit: fc48177, 26 pre-ML seeded vehicles with fixed seed timestamps. Includes assess, remaining_life with/without manager reference, and all battery-included appraisal states. Do not edit the golden JSON.

## Decisions taken without asking
- Preserve the entire pre-existing upstream import/security corrections/PRD as the branch baseline; do not revert to remote upstream. The subsequent M0 checkpoint necessarily contains these previously uncommitted changes.
- Persist owner-supplied standing rules in AGENTS.md and a durable milestone continuation index in CODEX_PROMPT.md; full detailed owner prompt remains in the conversation.
- Fixture mode forbids remote inference as well as public APIs. Native/inprocess local OCR is permitted. Service tests use MockTransport.
- Preserve existing Vercel durable-storage checks. Vision hosting cannot fix ephemeral main-API uploads by itself.
- Main API packages remain unchanged. Heavy model dependencies are isolated under apps/vision and offline requirements.

## Steps for the team
No deployment needed for M0. At later milestones configure private vision HMAC keys, durable upload storage and a team-owned service. Do not publish test-server QR links as ongoing reports.

## M1 core acceptance checkpoint
Built: shared geometric/text field rules; local RapidOCR with pinned offline models; signed, size-limited team vision service; provider fallback; persisted dealer-scoped analysis/audit; compatible /extract; accessible image overlays and editable field actions; 300-image synthetic evaluator; local Docker/deployment instructions. Inference cannot confirm readings. Existing manual capture remains usable without any provider.

Visual review at 390/768/1440 found a step badge inheriting number-marker sizing; fixed the selector and reran browser screenshots/axe. Concurrent local inference exhausted the original browser-test timeout; the disposable harness now gives OCR 60 seconds and those journeys 120 seconds. Application default remains 20 seconds. Serial Chromium execution verifies the actual ONNX provider with no skips.

Scene encoder runtime and offline export script are prepared, but weights/text embeddings have not been generated or evaluated. Real-photo calibration, Docker/Linux execution and optional second OCR provider/probe are not completed. They are not represented as active capabilities. The model card calls for in-domain testing before deployment. No trained detector exists yet (M5).

Additional decisions taken without asking:
- RapidOCR's declared cv2 dependency is pinned as opencv-python 4.11.0.86; no heavy package was added to API requirements. Disable RapidOCR runtime font/model downloads and require a local font, since its default initialization attempted a remote font fetch during initial testing.
- The service uses a killable subprocess with one aggregate timeout for requested tasks. This bounds total inference rather than leaving per-task workers running after timeout.
- A percentage geometrically associated with a charge label cannot also fill an adjacent health label. Service candidates are recomputed from validated OCR; barcode VINs are independently check-digit validated.
- Generated test uploads now live in disposable test storage, leaving the working uploads untouched.

Final M1 synthetic evaluation: 300 images, 240 held-out; health exact match on health-positive held-out images 90.83%; SOC false-health 0/100. See vision-eval.json (includes raw per-image results), m1-checks.json. Blur threshold 35 selected only on calibration rows; quality held-out precision 66.67%, recall 93.33%. Synthetic only. Next: M2 image reuse, private integrity review, capture-time and VIN guards.

## M2 implementation
Implemented private dHash/aHash metadata and camera timestamp retention; EXIF/GPS stripping; scoped image-history preview; serialized confirmation-time recheck; manager-only reasoned cross-vehicle override; private flags in Capture and evidence records; valid/uncertain VIN handling; additive EV-2427 synthetic VIN example and watermarked QR label. Existing correction flow keeps its positional confirm-call compatibility. Re-uploading identical bytes now preserves previously saved extraction metadata.

Decisions taken without asking:
- Compare camera dates as local calendar dates and explicitly label the camera timezone unverified; do not fabricate UTC from EXIF without an offset.
- Keep the new integrity structure separate from the existing public provenance string so sales and buyer allowlists remain unchanged.
- Refresh image-match checks at confirmation to catch evidence added after the initial draft. A GET preview is advisory; it cannot authorize a later mutation.
- Update the existing VIN-mismatch test to a check-digit-valid VIN, matching the requested invalid-VIN warning behavior, and update the browser inventory count to 27. Golden JSON remains untouched.

M2 checks: Ruff lint/format, Prettier, TypeScript, production build passed; 170 backend, 13 Chromium. See m2-checks.json. Next concrete task: shared eligibility seam and kalman-v2-shadow, preserving all golden outputs.

## M3 checkpoint
Shared eligibility preserves the frozen decision-engine outputs. Added pure-Python two-state Kalman shadow, Joseph updates, robust innovations, 80/95% bands, conditional 24-month probability, private API/UI comparison and decision snapshots. Sales/buyer payloads remain unchanged. Shadow context follows the primary Timeline to keep evidence and appraisal actions prominent. A compact saved synthetic backtest is available through a staff-only endpoint. See m3-checks.json, backtest.json, backtest.png and model-cards/kalman-v2-shadow.md.

Executed 2,000 parametric synthetic trajectories, seed 11: 4,924 next-reading opportunities; 4,858 estimates scored per method, 66 omitted under shared eligibility. Nominal 80% shadow band achieved 78.47% truth coverage; nominal 95% achieved 90.22%. The 95% band undercovers. Real-dealer and lab-cell evaluations remain Not yet evaluated; the model stays in shadow.

Decisions taken without asking:
- Preserve existing function outputs by moving only eligibility/grouping into a shared helper; golden JSON was not regenerated.
- Keep model operation timestamps at the API boundary; pure numerical estimates are deterministic and independently testable.
- Use a separate vehicle in snapshot tests to avoid altering an existing test's appraisal revision.
- Plotting uses Matplotlib only in the offline script; API requirement files remain unchanged. Synthetic backtest omits invalid physical source observations through the original eligibility rules and records omission counts.

Next concrete milestone: M4. Inspect the installed BLAST-Lite 1.1.3 API in a separate Python 3.12 environment; build attributable climate inputs and an actually simulated cohort artifact. No placeholder cohort health numbers may be supplied.

## M4 checkpoint

Built attributable, hash-checked 2025 hourly climate inputs and two upstream duty profiles, a 96-simulation BLAST-Lite builder, a 185,987-byte runtime artifact, pure-Python lookup and staff-only cohort cards including cold-start context. Unknown chemistry is explicitly unverified; unknown pack age yields no numbers. Sales, buyer reports, deterministic assessment and appraisal remain separate.

Executed the new cohort-based synthetic backtest (2,000 trajectories); retained original parametric JSON/figure. Shadow 80% truth coverage is 73.10%, nominal 95% is 88.07% on this generator. Both undercover; no promotion. See RESULTS.md and saved JSON.

Checks: 183 backend tests, 15 Chromium journeys, no browser skips; Ruff/format, Prettier, TypeScript and production build passed. Desktop/mobile cohort and updated figure inspected. See m4-checks.json.

Decisions taken without asking:
- Isolate BLAST in Python 3.12 `.venv-ml`; public PyPI worked after the configured mirror failed. Pin setuptools for h5pyd's distutils compatibility. Actual offline dependency versions/notices are in cohort-environment.json.
- Use explicit 365-day interpolation instead of the installed helper's 360-day resampling; avoid sample-index-based distribution interpolation. Record achieved rather than merely targeted EFC.
- Use spread across two duty scenarios, explicitly not calibrated population percentiles. Store raw extrema and monotone-envelope adjustments. All model mappings stay unverified generic proxies.
- Preserve the earlier synthetic backtest as backtest-parametric.json/png; current backtest.json identifies BLAST scenario truth.

Next: M5 detector converters, training/export/evaluation tools and optional runtime integration. No detector weights or team-labelled EV-lamp data are available; trained performance must stay Not yet evaluated.

## M5 checkpoint

Prepared COCO validation/conversion, explicit class mapping, Nano/Small-only GPU training and ONNX export, held-out prediction/evaluation scripts, Colab notebook, hash-verified team-weight download and optional vision runtime. Named output decoding avoids the three-class tensor-shape collision. EV-lamp classes stay gated behind labelled-image counts and recorded held-out recall. Private odometer/lamp flags persist through human confirmation without changing health eligibility; sales never receives them.

Checks: 190 backend, 4 local vision, 15 Chromium, all lint/format/type/build checks passed (m5-checks.json). No trained detector metrics exist.

Decisions taken without asking:
- Public TRODO description/license and Roboflow COCO export were reviewed; the raw Mendeley annotations could not be accessed. The raw converter explicitly refuses uninspected input and supports only reviewed COCO exports. BLOCKED raw format conversion pending archive inspection.
- No account-gated dataset, pretrained detector weights or GPU training was attempted. Team must supply exports, run training, native/ONNX parity and held-out evaluation, then fill actual hash pins. Runtime remains model_not_installed meanwhile.
- Custom training uses contiguous zero-based classes and an explicit final background slot. Other layouts fail safely. EV recall activation is recorded-positive, not a claimed safety threshold; domain acceptance remains separate.

Next: M6 scan-log proposals and capture form handoff.

## M6 checkpoint

Implemented private bounded CSV import, two labelled presets, manual column mapping, final stable BMS-SOH window, SOC-derived energy context, illustrative at-rest flags, persistent original CSV/provenance and editable form handoff. Import creates no reading or draft. Confirmed logs cannot be reused as independent evidence. Charge-labelled columns cannot map to health. The reference-capacity table remains deliberately empty.

Checks: 203 backend tests (13 new), 16 Chromium journeys, all lint/format/type/build checks pass. Capture screenshots inspected at desktop/mobile; corrected tab recovery and three-button arrangement, then reran the focused journey. See m6-checks.json.

Decisions taken without asking:
- Preserve original CSV in dealer-scoped database records rather than creating an unprotected file download; staff GET returns proposal summaries only. No CSV re-export exists.
- Require explicit units and timezone-bearing chronological ISO timestamps before proposing those fields. The existing form remains editable; missing dates are not invented.
- No reviewed EPA-variant capacity denominator exists, so derived energy never becomes SOH. Vendor export compatibility remains Not yet evaluated; sample logs explicitly identify synthetic data.

Next: M7 model ledger, assist provenance/counts and buyer-safe capture labels.

## M7 checkpoint

Implemented the 11-entry staff model ledger, actual saved synthetic evaluation summaries, bounded healthz availability merge, role controls, frozen proposed-field metadata and confirmation-time kept/edited flags. Manager assist tile counts stored dealer records only. Sales receives none of this tooling. The only added public field is the allowlisted reading capture label; web and PDF use the same immutable snapshot. Legacy readings keep null capture.

Checks: 208 backend tests, 17 Chromium journeys; lint/format/type/build pass after correcting a test formatting warning. Ledger screenshots inspected at 390/1440; browser also checks 768. Manual PDF has two pages, scan-history PDF three; capture values and exact-version QR verified. The three-page report keeps its closing QR block together; no clipped table/text. See m7-checks.json and scan-report-verification.json. Stored sample report URLs refer to disposable test servers, not hosted public reports.

Decisions taken without asking:
- Freeze the referenced proposal when the draft is created; later analysis cannot silently replace what was reviewed. Compare accepted values on confirmation.
- Bundle compact summaries generated from saved evaluation JSON, so runtime does not require full docs or execute benchmarks. Historical synthetic performance is labelled separately from provider availability.
- Keep ledger access staff-only and assist counters manager-only. Reports receive capture labels, never provider/version/scores or private logs.

Next: M8 documentation, product/PRD addendum, five-minute demonstration and landing-page capability disclosure.

## M8 checkpoint — Nov 30, 2026

Added the three-capability Intelligence landing section, as-built PRD addendum with test traceability, current scope/integration documentation, five-minute demo, pitch one-pager, VoltLens/integrity model card and exact local/host/model preparation handoff. Corrected the evaluation script's threshold-description text to use its actual configured value; existing measured JSON was not rewritten.

Checks: 208 backend, 4 local vision and 17 Chromium journeys, zero skips. New section inspected at 390/768/1440; fixed the low-contrast small kicker identified by axe and reran the complete browser suite. See m8-checks.json. M7 PDF checks remain applicable: no report-rendering change in this milestone.

Decisions taken without asking:
- Describe scene export as required pending work, correcting the abbreviated continuation index's misleading optional wording. Do not pretend installed scene inference or real detector performance.
- Omit landing-page metrics instead of hardcoding figures; staff ledger and documentation link actual saved outputs.
- Preserve historical QA artifacts and working data rather than committing incidental regenerated screenshots/PDF tokens from disposable tests.
- Publish only the instructed PRD addendum; the historical Word/PDF PRD remains unchanged and is not relabelled as current Intelligence documentation.

Current status: M0/M2/M3/M4/M6/M7/M8 implemented. M1 core implemented with scene/export/real-photo/Linux-container acceptance pending. M5 tooling/runtime integration implemented; raw TRODO inspection, datasets/GPU training/export/real evaluation pending. M9 optional not started. No push/deployment or working-data reset performed.

Next concrete work: complete licensed scene artifact preparation and numerical/preprocessing parity on non-uniform images, then real-photo scene evaluation. Detector work requires reviewed datasets and GPU training. Team commands and target-host prerequisites: HANDOFF.md. These model/data gaps are not closed by the successful software test suite.

## Owner steering after M8 verification

The owner has no GPU, licensed real datasets or camera photos and explicitly authorizes a synthetic-dataset prototype. Next work will generate original labelled synthetic dashboards, train/evaluate a CPU-capable experimental model and keep results labelled synthetic. Real-photo validation remains out of scope for this prototype acceptance; it is not replaced by invented metrics. No extra buyer exposure or model decision authority is authorized.

## Synthetic CPU prototype checkpoint — Dec 2, 2026

Completed the owner-approved alternative: original watermarked scene/dashboard renderer, actual CPU ridge training for scene/lamp/odometer proposals, held-out evaluation, opt-in service path with hash checks, synthetic disclosure in capture/flags/ledger, dashed region overlay/text equivalent and one-command demo launch. Original RF-DETR/OpenCLIP artifacts and real-photo validation are deferred from prototype acceptance, not claimed executed. No EV-specific warning class is enabled.

Executed: 840 training scenes plus 800 training glyph crops, 280 held-out scenes (separate seed, same renderer). Scene99.64%, four-class region mAP50 89.11%, odometer exact match45% on20 images, SOC false-health0/40. See synthetic-prototype-eval.json, including source/model/dataset hashes and all class denominators. These are synthetic-only results; weak odometer OCR is explicitly retained rather than replaced with labels.

Checks: 212 backend,5 vision,18 Chromium,zero skips; lint/format/type/build and start-script shell syntax passed. Actual capture screenshots reviewed390/768/1440; improved spacing and reran browser suite. Engine golden and main API requirements unchanged. See synthetic-prototype-checks.json. No weights, full generated dataset, secrets or working uploads committed.

Decisions taken without asking:
- Use original lightweight CPU ridge heads plus contour proposals under the owner's no-GPU instruction, explicitly distinct from RF-DETR/OpenCLIP. Keep those pipelines for future real-data work.
- Default prototype off; explicit startup flag overrides only that launch. Fixture mode still executes local inference without network.
- Require installed artifact hash to match the saved evaluation before ledger attribution. Preserve synthetic wording through validated private flags.
- Save seven watermarked demo scenes, full generated images/learned weights ignored. No external datasets or paid AI services used.

Intelligence prototype acceptance complete under the owner's amended scope. Remaining non-prototype acceptance: real-photo/dealer validation, actual RF-DETR/OpenCLIP paths, Linux/container/host verification and optional M9. Next authorized task: Council C0 on feature/voltvault-council; see COUNCIL_PROMPT.md.

## Council continuation — Dec 8, 2026

Intelligence remains complete under the owner-approved synthetic prototype scope. Council Build 1 now adds a pure advisory engine without changing interval-v1, pricing, public reports or existing workflows. Owner removed the standalone Council API and optional LLM; four-build plan and exact checks are in ../council/PROGRESS.md. Build 1 checks: 267 backend / 55 Council / 26 golden, 18 browser passed, lint/format/type/build passed. Three builds remain.

Council Build 2 complete: VoI/counterfactuals/reading trials and two additive synthetic examples. 281 backend, 69 Council, 26 golden; 18 browser passed. Two of four Council builds remain. See ../council/PROGRESS.md.


### Integration follow-up · durable photo evidence

JPEGs now share the dealer metadata transaction and database backup. Existing disk uploads can be copied with the idempotent backfill. See [integration audit](../reference-integration.md) for verification and deployment prerequisites. The earlier native OCR smoke attempt reported provider unavailable inside the sandbox. The installed in-process OCR provider read the synthetic 92% health sample in the fresh-process test.

Hosted-mode follow-up verified managed PostgreSQL URL handling, secure cookies and matching public and printed QR links. See [release settings and checks](../reference-integration.md).

### December 10 · operational dashboard

Decisions taken without asking: reuse the reference interface and its existing visit links for role-specific tasks. Use the saved appraisal revision for the newer-evidence indicator. Keep local model configuration inactive under the no-LLM rule. Latest full checks: 348 Python tests and 12 Chromium journeys passed. Ruff, TypeScript and production build passed. Frontend formatting continues to flag 12 reference files.

### Configured model connection
The user explicitly requested enabling the supplied provider. Replaced hard-disabled adapters with AI_ENABLED opt-in. Fixture mode still disables provider calls. Local backend health is OK. No Ollama listener is available at port 11434, and no Ollama executable was found. Actual inference remains blocked on installing/running the configured provider.

### Prototype deadline fallback
User requested skipping unavailable features ahead of the prototype round. Disabled the unavailable local model with AI_ENABLED=false and restored DATA_MODE=fixture for deterministic public-data behavior. Existing manual capture and browser/local OCR remain the capture paths. The provider integration is optional.

### Pre-push feature review
User requested pushing working features only. Removed the unverified provider opt-in implementation from this release. The photo/chat model adapters retain their disabled behavior. Local AI_ENABLED=false and DATA_MODE=fixture. Browser/manual capture remains available. Full release checks are in progress.

Pre-push checks completed: 348 API/vision tests and 12 Chromium journeys passed, zero skipped browser tests. Ruff, Python formatting, frontend formatting, typecheck and production build passed. PDF matched its saved values and exact version QR, with internal valuation absent. See docs/prototype-release-checks.json. Unverified provider opt-in changes were removed and fixture mode retained.
