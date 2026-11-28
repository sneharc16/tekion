# VoltVault standing rules

Read at the start of every session. VoltVault (formerly Battery Timeline) is an independent Tek-Qubit hackathon concept. All seeded inventory is synthetic; no Tekion endorsement, private integration or certification is claimed.

## Autonomy
Work autonomously on CODEX_PROMPT.md milestone by milestone. Choose the safe interpretation and record decisions in docs/ml/PROGRESS.md. Fix failed checks before advancing; mark individually blocked tasks with exact prerequisites. Create local commits on feature/voltvault-intelligence. Never push, open PRs, deploy, upload weights, send messages, run scripts/reset.py or delete working data/uploads. Environment approval requirements still apply.

## Invariants
- assess/interval-v1, remaining_life and appraisal retain byte-identical behavior. Never regenerate apps/api/tests/golden/engine_v1.json to accept a change.
- Models propose/flag only; only explicit existing human flows confirm evidence, change pricing/policy or publish/revoke reports.
- Charge is never health. Every value associated with charge remains charge or ambiguous.
- No paid/third-party AI APIs or LLM calls. Images stay on team infrastructure.
- DATA_MODE=fixture makes zero network calls. Tests need no GPU, network or large weights.
- All ML outputs have model/rule version, artifact hash or rule version, provider, UTC timestamp and input ID.
- PublicReport is an allowlist: only the explicitly authorized capture-method addition in M7 is permitted. No internal ML/flags/attachments/public pricing.
- Sales sees no attachments, runs, integrity, shadow/cohort or decisions; technicians see no pricing.
- Main API requirements stay free of torch, onnxruntime, OpenCV, numpy, pandas and scikit-learn. Heavy inference belongs in apps/vision; offline tools use requirements-ml.txt.
- No AGPL/ultralytics runtime. Non-commercial data stays research-only; track all licenses in docs/ml/licenses.md.
- Metrics come from actually executed scripts and saved JSON; otherwise say Not yet evaluated. Label synthetic results.
- Preserve endpoints/keys and accessible names, or update affected tests with equal visible/accessible labels.

## Conventions and layout
FastAPI routes: apps/api/app/main.py; pure Python domain.py; scoped JSON persistence store.py; security.py allowlists; contracts.py public schema; ml/ light shared logic. React/Vite in apps/web/src; scoped style.css tokens, lucide icons, no UI kit. Heavy inference apps/vision; offline scripts/ml and ml; tests apps/api/tests, apps/vision/tests and tests/*.spec.ts. Docs docs/ml.

Ruff line length 100. Errors use fail(code,message,status). Mutations enforce actor/permit/dealer scope, serialized writes and appropriate revision/idempotency, with audit. All visuals have text equivalents; inspect 390/768/1440 px.

## Checks after each milestone
```
.venv/bin/ruff check apps/api scripts apps/vision ml
.venv/bin/ruff format --check apps/api scripts apps/vision ml
.venv/bin/python -m pytest apps/api/tests -q
npm run format:check
npm run typecheck
npm run build
npm run test:e2e
```
Use disposable test databases. Never reset the working database. Preserve ignored runtime data, secrets, model weights and generated evaluation images outside commits. Record exact results, commit each milestone and continue; checkpoint at a milestone boundary if session capacity is exhausted.
