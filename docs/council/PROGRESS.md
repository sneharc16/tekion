# Council progress

## Build 1 of 4 complete — Dec 8, 2026

Implemented frozen, typed case files; hash-based freshness primitives; closed actions; five deterministic stakeholder modules; ten scheme contracts and critical questions; semantic verifier; preference-based defeat and grounded labelling; bounded three-round protocol; evidence-gated position changes; advisory judge and dissent.

Checks: 267 backend tests (214 at Council baseline), including 55 Council tests and 26 unchanged golden engine cases. Ruff, Python formatting, frontend formatting, typecheck and production build pass. Existing Chromium journeys: 18 passed, zero skips, synthetic vision enabled. Initial sandbox server launch failed; permitted rerun passed. Saved results: build1-checks.json, c0-checks.json. Core-only CPU timing across 26 synthetic seed cases: core-timing.json.

No new Council HTTP endpoints, interface, feedback persistence or public payload fields. Existing application workflows remain intact. Guardrails.md distinguishes tested core guards from pending UI/role integration.

## Remaining three builds

2. Value-of-information, hypothetical test counterfactuals, reading trials and additive synthetic examples.
3. Manager Council interface through the existing vehicle read flow, sanitized technician requests, browser-local feedback/settings labelled clearly. No standalone Council API.
4. Adversarial casebook, synthetic evaluation, responsive/accessibility verification, docs/demo/pitch and handoff.

## Decisions taken without asking

- Owner's latest scope removes the standalone Council API and optional LLM. Existing VoltVault backend stays.
- Council branch feature/voltvault-council follows the specific Council brief.
- Use actual shadow status estimated, cohort status context and actual Reading.source literals.
- Free text and volatile ML timestamps never become facts. Only typed known flags and numeric outputs enter the hash.
- Context cannot justify offers, even where an agent mandate suggests otherwise. No preferred-extension search: grounded semantics is authoritative.
- Council weights/test cost are explicit demo assumptions, separate from appraisal POLICY.
- Hypothesis 6.148.9 added to dev dependencies only. Runtime locks and engine golden JSON unchanged.
- Server-audited run history/settings/feedback are removed from scope. Local feedback will never be presented as a server audit.
- No push, deployment, reset or working-data deletion performed.

Next concrete step: Build 2, reconstruct safe hypothetical readings from typed facts, compute bounded information-value scenarios, then add the reading-trial menu.
