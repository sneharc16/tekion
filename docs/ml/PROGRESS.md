# VoltVault Intelligence progress

Updated Nov 29, 2026. Branch feature/voltvault-intelligence. No push, deployment, model upload or working-data reset.

## Milestone status
- M0: complete. 83 backend tests pass (57 original + 26 golden cases), all baseline frontend/lint/build checks pass, 11 Chromium journeys pass.
- M1: next — shared fields, signed vision boundary, overlay and actual evaluation.
- M2–M8: not started.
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
