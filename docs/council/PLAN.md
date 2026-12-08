# Latest scope: four Council builds (owner instruction Dec 8, 2026)

The owner removed the new standalone API feature and requested the remainder in3–4builds. Keep existing VoltVault endpoints/backend; do not add the proposed /council REST surface, external integrations or optional LLM tier. Group prior milestones into4tested commits:

1. C0–C3 and deterministic C4 core: frozen facts, schemes/agents, verifier, grounded judge and bounded reproducible protocol.
2. C4 value-of-information/counterfactuals plus C8 trials and synthetic examples.
3. C6 UI integrated through existing vehicle detail reads; no new Council endpoints. Existing report/offer actions unchanged. Review feedback/settings that require the removed persistence API will be local-only and visibly labelled or deferred, never claimed server-audited.
4. C7/C10 adversarial casebook/properties/synthetic evaluation, responsive/accessibility checks, docs/demo/pitch and final handoff.

No Council run-history/feedback/settings REST API will be built. Existing dealer/role boundaries still enforce manager-only Council fields and technician-only sanitized requests. AllG1–G18 evidence/decision guards still apply wherever that surface exists. Missing server persistence is an explicit scope tradeoff, not a silent security exception. Build count is not a promise about subscription windows.

---

# Council implementation plan — Dec 8, 2026

Starting branch feature/voltvault-council from Intelligence commit93f4fe9. Read AGENTS, CODEX_PROMPT, COUNCIL_PROMPT, ML progress/methodology and current domain/detail/security/integrity/model code. Working data, uploads and all integration/security corrections remain authoritative. Full Council scope is the owner's conversation brief; COUNCIL_PROMPT preserves a detailed continuation index.

## Baseline

Immediately preceding executed checkpoint:212 backend tests,5 local vision tests,18 Chromium journeys with prototype enabled, zero skips; all lint/format/type/build checks pass. Saved evidence: ../ml/synthetic-prototype-checks.json. Golden snapshot contains26 cases and remains unchanged. C0 rerun results will be saved in c0-checks.json; no prior result is represented as a new run.

## Available inputs

M1 actual RapidOCR/text field rules and persisted vision runs; M2 dHash/camera/VIN integrity; M3 kalman-v2-shadow; M4 actual cohort-v1; M5 owner-approved opt-in synthetic CPU detector alternative; M6 CSV proposals; M7 ledger/assist all exist. Original OpenCLIP/RF-DETR weights, real-photo training and optional LLM/voice are absent. Consume only saved outputs that exist; missing optional modules produce absent facts and dormant schemes.

## File-level sequence

| Milestone | Files and acceptance |
| --- | --- |
| C0 | council/__init__,config; architecture tests; plan/progress/guardrails; pinned dev-only Hypothesis; baseline checks |
| C1 | facts.py/casefile.py/policy.py/actions.py; frozen allowlisted facts, stable ids/hash, golden unchanged; seeded and injection tests |
| C2 | schemes.py/agents/*/protocol.py;10schemes,blind first round,explicit mandates,CQs,budgets |
| C3 | verifier.py; premises/actions/numbers/attacks/G12 verification; preserved strikes and reasons |
| C4 | framework.py/judge.py/voi.py/counterfactual.py/brief.py; textbook grounded semantics, closed deterministic verdict, bounded quadrature/hypotheticals |
| C5 | main.py orchestration only; scoped run/feedback/settings records; stale hash; technician requests; manager stress/audit; no public additions |
| C6 | Council.tsx/settings/dashboard/evidence requests; responsive debate/map/text/feedback/stress UI with advisory labels |
| C7 | casebook>=30;Hypothesis/metamorphic/adversaries;actual2000simulation and redteam JSON/PNG; browser/privacy/axe |
| C8 | prosecution/defense,trials,additive28/29seeds; current evidence actions remain separate |
| C10 | research-backed docs,PRD addendum,demo,pitch,landing,complete guardrail traceability |
| C9 optional | Only after core checks; separately committed AGENTS exception then local-only mocked Ollama boundary. No weights downloaded. |

## Decisions and mismatches

- User expressly authorized Council branch after Intelligence; that scoped instruction supersedes the standing Intelligence branch name.
- Actual shadow status is `estimated`, not `OK`; cohort interval is `interval`, status `context`. Facts will match code rather than prompt shorthand.
- Actual source names are Independent test, OEM diagnostic tool, OEM dashboard, Manual transcription, Third-party scan tool log; scan uses unchanged4pp fallback. Source tiers are a separate Council assumption.
- assess embeds its raw last reading; never copy assessment wholesale into case files. Free-text warnings/reasons/notes/transcripts/log cells must not become facts. Known warnings become enumerated codes; identity strings are opaque references only, not arguments.
- `detail()` computes/caches assessment and adds runtime provenance timestamps. Builder itself receives pure data, recomputes unchanged numeric outputs as needed and excludes volatile timestamps to avoid false staleness. Database current-hash helper belongs at the API boundary in C5, not in pure council modules (G1).
- G3 is stricter than hold_battery_claim's valuation wording: add an explicit appraisal-kind base-offer fact derived through the case builder. EVSI/counterfactual monetary quantities must be stored as typed derived quantities with formula/input provenance before narration, never invented agent params.
- S4 cannot directly support offer actions despite Seller's mandate mentioning consistency; G6 wins. Context supports consistency attacks/testing only. Shadow remains advisory.
- Unconditional monotonic support after ANY new higher reading conflicts with integrity/pack/measurement safeguards. C7 property must state valid comparable nonconflicting addition preconditions; include counterexamples for surprising jumps rather than weaken guardrails.
- No preferred-extension search unless bounded and useful; grounded semantics is the required decision semantics.
- Hypothesis is pinned only in requirements-dev, never runtime locks. Network installation needs environment approval, not task permission.
