# VoltVault Intelligence implementation plan

Prepared Nov 29, 2026. Full owner brief: conversation; continuation index: CODEX_PROMPT.md. Current baseline: imported upstream 75ef2d1 plus local integration fixes and PRD v2.0. All pre-existing uncommitted changes will be checkpointed, not discarded.

## M0 guardrails
Golden JSON generated before any implementation change against an isolated freshly seeded database with a fixed seed timestamp and Nov 16 assessment clock. First commit fc48177 contains only that file. 26 original vehicles; assessment, life with/without pricing reference, and yes/no/unknown appraisal included. Tests compare canonical JSON bytes, without changing the source snapshot.

Baseline check logs: baseline-checks.json and baseline-browser.json. Original backend count 57; 26 snapshot cases add coverage. Baseline formatting/lint/typecheck/build are exercised, not inherited from the PRD. Existing security, exact origins and durable-storage guards are authoritative.

## File-level sequence
| Milestone | Implementation files | Acceptance |
| --- | --- | --- |
| M1 | apps/vision/app.py, pipeline.py, requirements, Dockerfile; apps/api/app/ml/fields.py, vin.py; adapters/vision.py and extraction.py; main.py analysis routes; web EvidenceOverlay.tsx and Capture; scripts/ml/*vision*; tests | Unconfigured/manual flow intact, explicit confirmations, HMAC/roles/legacy shape, 40+ safety cases, zero evaluated SOC false-health |
| M2 | ml/integrity.py, upload/draft/confirm, store additive demo; Capture/evidence UI | Same-dealer image matches; manager-only review; no EXIF GPS retention; no sales leaks |
| M3 | domain eligibility seam; ml/config.py and kalman.py; shadow UI/decision audit; backtest_health.py | Golden unchanged, Bayesian numerical tests, real executed synthetic backtest, no pricing/report dependency |
| M4 | offline BLAST builder, climates, artifact; cohort_map.py/context; UI | Verified API and licenses; unknown when artifact absent; honest pack proxy context; no baseline health invented |
| M5 | ml/detectors converters/training/eval/notebook; fetch_models.py; optional vision tasks | No forbidden/gated automatic downloads, SHA pins, untrained models explicitly not installed |
| M6 | ml/logs.py, presets/references, API ingestion and Capture import | Bounded CSV, no expression evaluation, proposals only, no unsupported capacity denominator |
| M7 | registry, models API/UI; assist provenance; capture field in contracts/report | Server-side role filtering, real record counters, public allowlist remains narrow |
| M8 | README/env/methodology/boundaries/scope/addendum/demo/pitch/results/licenses | Evidence-backed claims and complete deploy/run steps |

## Mismatches and risks
- AGENTS.md/CODEX_PROMPT.md were absent; the supplied rules and continuation index are being persisted.
- LocalImageStore already rejects missing persistent upload configuration on Vercel. Do not restore upstream /tmp fallback. Vision solves inference availability only; durable upload hosting is a separate requirement.
- Main API demo sessions are signed; preserve test_sync_security.py and exact-origin enforcement.
- Fixture mode cannot call even the team's remote vision service: use local providers or unavailable; remote integration is exercised through MockTransport only.
- No registered scene/detector weights: present not-installed states until licensed artifacts are pinned. Do not fabricate embeddings or pretrained output.
- Native OCR currently returns text without geometry. Overlay must render text equivalents without inventing coordinates; real boxed OCR lives in the optional vision service.
- Synthetic image scores do not establish real-photo accuracy. License/model downloads and GPU training may remain team prerequisites.
- Existing uncommitted app/document sync needs a separate preservation checkpoint after the mandated snapshot-only first commit.
