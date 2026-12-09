# VoltVault Intelligence — as-built PRD addendum

Version 1.0 · Nov 30, 2026 · supplements the Nov 28 VoltVault PRD v2.0. Team: **Let's Crack It!**. Event selected by the team: **Tekion Tek-Qubit: Women of Impact 2026**, Sustainability theme, **EV Trade-In Battery Health Estimator**. This is an independent hackathon concept inspired by public dealership workflows, not an endorsed Tekion product or private ARC integration. All seeded inventory and sample diagnostics are synthetic.

## Problem and product decision

A dealership may receive battery evidence as screenshots, scan-tool exports and observations spread across service visits. A charge percentage can be mistaken for battery health; a reused screenshot or wrong VIN can be associated with another car; sparse history makes an appraisal uncertain. Transcribing these records is slow, and an unexplained AI score would add another unverifiable claim.

VoltVault carries the service lane's confirmed evidence into the appraisal desk and a privacy-safe buyer report. Intelligence reduces transcription and makes review issues visible. It does not replace the person who confirms the observation or the manager who accepts the offer.

**AI proposes. Evidence decides. A person confirms.**

Differentiation is the connected service → evidence → appraisal → report workflow, with pack boundaries, immutable decisions and buyer disclosure. Longitudinal battery products already exist; no competitor-exclusivity claim is made. Reduced waste and better EV resale confidence are intended benefits, not measured carbon savings or resale uplift.

## Users and access

| User | Intelligence capability | Explicit boundary |
| --- | --- | --- |
| Technician | Analyze a photo, inspect boxes/flags, import a CSV, confirm reviewed evidence, inspect model context | No pricing controls or manager image-reuse override |
| Appraiser / manager | All staff evidence, reasoned image-reuse override, model ledger, aggregate assist audit, unchanged appraisal workflow | Models cannot accept offers, exclude evidence or publish |
| Sales | Permitted summaries and dealer-issued reports | No images, integrity flags, vision runs, shadow/cohort or decisions |
| Buyer | Exact published report with masked VIN and reading capture labels | No model names/scores, attachments, staff identities, internal valuations or flags |

All permissions are enforced server-side with dealer-scoped lookup. A role selector requests a signed demo session; it is not production identity management.

## Requirements and acceptance

“Implemented” means code plus stated checks, not real-world model validation. M1 and M5 are partial because the remaining artifacts/data are explicit acceptance work.

| Milestone | As-built outcome | Evidence / test traceability | Status |
| --- | --- | --- | --- |
| M0 | Frozen seeded engine output, plan, baseline and branch | `test_engine_snapshot.py`, `golden/engine_v1.json`, `ml/baseline-checks.json` | Complete |
| M1 | Signed team service, real local CPU OCR, quality metrics, geometric fields, provider chain, image overlay and manual fallback | `test_fields.py`, `test_vision.py`, vision tests, `vision-overlay.spec.ts`, `evidence.spec.ts`, `ml/vision-eval.json` | Core implemented; scene artifacts, real photos and Linux/container acceptance pending |
| M2 | dHash/aHash, capture time without GPS, valid-VIN mismatch guard, manager-only cross-vehicle reuse reason, additive synthetic VIN case | `test_integrity.py`, `integrity.spec.ts` | Implemented |
| M3 | Pack-aware pure-Python Kalman shadow with 80/95% bands, robust innovations, conditional probability, private decision audit | `test_kalman.py`, `shadow.spec.ts`, golden test, `ml/backtest.json` | Implemented; real-dealer calibration pending |
| M4 | Actually simulated BLAST-Lite artifact, 48 monthly scenario rows, interpolation, explicit unverified chemistry/climate assumptions | `test_cohort.py`, `cohort.spec.ts`, `ml/cohort-build.json` | Implemented as illustrative context |
| M5 | Dataset validation, training/export/evaluation scripts, hash-pinned optional ONNX runtime and private flags | `test_cluster.py`, vision tests, `ml/detectors/README.md` | Tooling implemented; raw TRODO inspection, trained weights and real evaluation pending |
| M6 | Bounded CSV presets/manual mapping, stable SOH window, SOC-derived energy context, editable handoff and persistent provenance | `test_scan_logs.py`, `scan-log.spec.ts` | Implemented; actual vendor exports not yet evaluated |
| M7 | 11-entry model ledger, frozen assist proposals, actual stored-record counts, allowlisted capture label in web/PDF | `test_ledger.py`, `models.spec.ts`, `workflow.spec.ts`, `ml/*report-verification.json` | Implemented |
| M8 | Documentation, capability disclosure, demo, pitch and deployment handoff | `upstream.spec.ts` responsive/axe checks; `ml/m8-checks.json` after final run | Implemented; final run recorded separately |
| M9 | Voice, range illustration, underbody analysis, EVBattery research | No implementation claims | Not started; optional |

Python test paths are relative to `apps/api/tests`; browser paths to `tests`. Source/runtime artifacts are in `apps/api/app/ml`, heavy service in `apps/vision`, offline work in `scripts/ml` and `ml`.

## End-to-end behavior

### Photo review

1. Open an existing visit; upload an image. The API verifies/re-encodes it and stores only approved metadata. A client blur hint is advisory.
2. Explicitly request extraction. The selected provider returns OCR, quality and available task outputs; the API validates/reclassifies them and stores a scoped run.
3. Health, charge, date, mileage and VIN fields have text equivalents and boxes when actual OCR coordinates exist. Charge cannot populate health. Ambiguous/multiple health values require review. Native text-only OCR never invents boxes.
4. Use individual values, edit the existing review form and explicitly confirm. Analysis itself creates no confirmed reading. Integrity checks run again at confirmation.
5. The transaction persists evidence and deterministic assessment. Source proposals and accepted-versus-edited fields remain frozen. Later analysis does not replace the reviewed proposal.

### CSV review

CSV is limited to 5 MB, 200,000 rows and bounded headers. No formulas or expressions execute. Recognized labelled presets or a person's explicit mapping yield proposals, not automatic drafts. A stable final SOH window gives one observation, not hundreds of independent points. SOC-labelled columns cannot be mapped to health. Derived energy requires sufficient SOC movement and stays energy: the reviewed EPA capacity reference table is empty. The import fills editable fields only after a person requests it.

### Appraisal and report

`interval-v1`, remaining-life and appraisal numerical outputs remain frozen by the original golden cases. New ML information cannot adjust a price, change a policy or authorize a report. Existing double-counting and evidence-review rules continue. Accepted offers and published reports are immutable; new evidence does not silently rewrite them.

Buyer disclosure adds only `capture`: Manual entry; Photo, reviewed by staff; Scan-tool log, reviewed by staff; or null for legacy records. Both public web and PDF derive from the same sanitized snapshot. QR resolves the exact published version/status; it is not manufacturer verification.

## Model interpretation and safeguards

- Health means usable capacity relative to a measurement reference, never charge, range or a charging limit.
- Same-day correlated observations count once; old packs are isolated. No eligible observation means no numerical vehicle health from the shadow prior.
- Kalman source noise, rate prior and process noise are explicit assumptions. Nominal Bayesian intervals are conditional on that model; synthetic tests show undercoverage. Real-dealer coverage within ±5 percentage points of nominal is a prerequisite to proposing promotion, not automatic approval.
- Cohort p10/p50/p90 values describe spread across illustrative simulation scenarios, not calibrated vehicle population percentiles. All current chemistry mappings are unverified proxies. Ambient climate is not pack temperature or known lifetime exposure.
- A warning lamp/image match/high reading is a review prompt, not proof of fraud, a diagnosis or automatic exclusion.
- Every assist has provider/rule/model provenance and input reference. Public report schemas omit this internal tooling.

## Measured results and acceptance limits

See [RESULTS](ml/RESULTS.md) and linked JSON for actual scripts, counts and assumptions. The synthetic vision set recorded 0 false-health results among 100 charge-only cases; this does not establish zero error on real photos. Current cohort-generated synthetic shadow coverage is below both nominal interval levels. No real-dealer accuracy, detector performance, pricing uplift or carbon-savings metric is claimed.

The original backend baseline was 57 tests; M7 reached 208, plus 4 local vision tests and 17 browser journeys. M8's exact rerun is recorded in [m8-checks.json](ml/m8-checks.json). Browser checks include 390/768/1440 widths; physical phones, manual screen readers and another-machine installation remain separate acceptance work. PDF snapshot/QR checks are linked in RESULTS.

## Architecture and operational requirements

The main FastAPI deployment remains light; heavy inference packages are isolated in the vision service and optional local development environment. No paid AI provider, API key or LLM is required. Team service requests are HMAC authenticated and bounded. Fixture mode makes zero network calls; missing providers do not disable manual capture. Public APIs retain live/cache/fixture provenance.

Persistent database and upload storage are required independently of the inference host. Signed demo sessions and exact origins are retained from the integration corrections. Root Vercel configuration points to the separately hosted upstream API; this build has not changed a running deployment. [HANDOFF](ml/HANDOFF.md) specifies local commands, host variables, model preparation and skipped deployment steps.

## Open work and product decisions

Required remaining acceptance: actual scene export/text embeddings, real-photo scene/OCR evaluation, Linux/container execution, raw TRODO annotation inspection and detector training/export/evaluation on licensed data. Real-dealer calibration is a future promotion gate; the shadow stays non-decision-making regardless of those tasks.

Product decisions still requiring later evidence: production authentication/retention, any ML promotion, minimum EV-warning recall, any buyer range exposure, and suitability of the inherited long-horizon capacity-reference display. Cold-start context and buyer capture disclosure are already authorized and implemented within their stated scope. No expansion into lease predictions, generic pricing, telematics, battery insurance or private Tekion APIs occurred.

## Approved prototype scope amendment — Dec 2, 2026

The owner explicitly has no GPU, licensed external datasets or team photos and requested a synthetic-data prototype. M1/M5 prototype acceptance therefore uses original watermarked scene/dashboard drawings and CPU-trained ridge classifiers with contour localization, replacing the pending OpenCLIP/RF-DETR training requirement for this round. The original pipelines remain prepared, not executed. This alternative is opt-in, labelled synthetic-trained throughout capture and the private ledger, has no EV-specific warning classes, and keeps all original evidence/role/report boundaries. Results and limitations are in `ml/synthetic-prototype-eval.json` and the synthetic model card. Real-photo validation is deferred, not claimed complete.
