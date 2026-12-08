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

## Build 2 of 4 complete — Dec 8, 2026

Added deterministic information-value quadrature, derived scenario facts, coarse hypothetical test reruns, and a reading trial with Prosecution/Defense/Skeptic. Every hypothetical uses the unchanged domain functions and retains unresolved integrity. No reading or decision is saved by Council. Shadow/cohort beliefs remain separate from vehicle measurements. Cost, noise and loss weights are labelled assumptions. Counterfactuals are coarse conditional scenarios, not guaranteed thresholds.

Added council-28 (old dashboard-only evidence) and council-29 (unexplained BMS jump) through an additive seed function; existing ids are untouched. Synthetic inventory is now 29. Updated the one hard-coded browser inventory assertion deliberately.

Checks: 281 backend tests, including 69 Council and 26 golden cases; lint/format/type/build pass; 18 Chromium passed, zero skipped. Full review including VoI and 13 reruns across 26 synthetic seed cases: maximum 151.24 ms, median 122.81 ms locally, saved in build2-scenarios.json. Exact check evidence: build2-checks.json.

Decisions taken without asking: an independently corroborated unusual observation can stand; unresolved reused-image/VIN integrity still bars reliance. Historical observations within a supported trend do not make its newest reading stale. Preserve the current offer as an option after a test; disclose numerical clipping separately. Never claim these assumption-based calculations predict dealer outcomes.

Two builds remain: Build 3 interface/role integration through existing vehicle reads; Build 4 adversarial evaluation, responsive checks and final docs.
