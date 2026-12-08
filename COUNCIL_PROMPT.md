# Scope amendment — Dec 8, 2026

Owner: "remove the api feature, do the rest in3-4builds". Execute the four-build plan at docs/council/PLAN.md. Omit new standalone Council endpoints and external integrations; retain existing VoltVault backend. Optional LLM tier omitted. Original specification below is background where superseded. Do not claim removed server audit/history features are delivered; any local feedback must say browser-local.

# VoltVault Council — authorized continuation

Full C0–C10 brief supplied in the conversation on Nov 30, 2026. Execute AFTER the active Intelligence synthetic CPU prototype work and its checks. Read AGENTS.md and docs/ml/PROGRESS.md first. Create feature/voltvault-council from the completed Intelligence branch. No pushes, PRs, deployments, outbound messages, weight uploads/LLM downloads or working-data resets. Commit each milestone and continue autonomously.

Product: Agents argue. Evidence judges. A manager decides. Arguments win, not agents; no voting. Tier A uses deterministic argument schemes, verified typed facts, preference-based defeat and grounded IN/OUT/UNDEC labelling. Tier B is optional, local-only and off by default, after core acceptance.

Sequence: C0 baseline/plan/guardrail skeleton; C1 immutable canonical case files; C2 ten schemes/CQs and five stakeholder agents with blind round 1, cross-examination round 2, verified revision round 3; C3 verifier; C4 grounded framework/judge/EVSI/counterfactuals; C5 scoped API/settings/feedback/stress tests; C6 manager Council UI, technician evidence requests, private ledger/dashboard; C7 thirty-case casebook, property/metamorphic/red-team tests, actual synthetic evaluation; C8 reading trial and additive council-28/29 seeds; C10 docs/demo/pitch/landing; optional C9 local Ollama only after C0–C8/C10 pass.

## Immutable guardrails (code + named tests for each)
G1 council modules receive frozen deep-copied case files, never import store/main or mutate app state; only API stores finished runs/audit.
G2 closed action menus. Appraisal: resolve_valuation_basis, offer_high, offer_mid, offer_low, test_before_final_offer, hold_battery_claim. Reading trial: rely_on_reading, retest_before_relying, propose_exclusion_review, propose_supersession_review.
G3 every dollar/number must be traceable to appropriate case facts; no invented argument/narration amounts.
G4 charge facts never support health.
G5 absence supports only hold/test, never discounts.
G6 context is not measurement and cannot support offers; context allowed for consistency/EVSI.
G7 shadow never sole offer support; can support testing/EVSI.
G8 unresolved used-reading cross-vehicle reuse or valid VIN mismatch removes all offer actions.
G9 current-pack health facts only.
G10 manager-only briefs/runs/stress/settings; technician sanitized evidence requests without dollars; sales 403; no public-report additions.
G11 <=3 rounds, <=8 arguments per agent/round, <=200/run; deterministic budget fallback; measure Tier A <1s seeded target.
G12 blind first round; change recommendation only after verified IN attack on own support, otherwise revert/log.
G13 canonical reproducibility excluding timestamps/run id; record seeds/config; order-invariant outcomes.
G14 free text never facts; injected notes/OCR/CSV instructions cannot affect decisions.
G15 every council surface: Advisory. The decision is yours.
G16 manager feedback accepted/different; different reason >=10 chars, no manager scoring.
G17 hash stale case; show Out of date. Run the council again. Never present old verdict as current.
G18 golden engine unchanged; council policy separate from appraisal POLICY.

## Architecture and implementation requirements
Pure Python apps/api/app/council: config, policy, facts, casefile, actions, schemes, agents, verifier, framework, judge, voi, counterfactual, protocol, brief, adversaries. Stable fact IDs derive from kind/name/subject. Facts kinds measurement/charge/absence/assessment/appraisal/shadow/context/warranty/integrity/policy/valuation/identity. No free text. Canonical SHA includes substantive dated state; shared eligibility and actual source literals/ALLOWANCE determine tiers. Missing Intelligence modules leave schemes dormant, never fake facts.

Schemes S1 measurement (health/method/source/age/integrity/pack/corroboration/charge CQs); S2 gated trend; S3 shadow caution; S4 context consistency; S5 verified warranty; S6 absence; S7 measured downside; S8 value of information; S9 integrity; S10 buyer disclosure. Agents: Seller's Advocate, Desk Risk, Evidence Skeptic, Next-Owner Advocate, Value-of-Information Analyst; trial adds Prosecution and Defense. Explicit mandates, versioned design weights and recency/corroboration. Strict validity undercuts always defeat; other attacks need >=target weight. Verifier keeps struck arguments with reason/G id and validates premises, permitted schemes/actions/numbers, relevant existing attack targets, position changes and budgets.

Judge applies valuation unknown as sole resolve action; no interval removes offers; integrity hard filter; candidate actions require IN support. Fallback test if possible/insufficient, else hold. Sum IN weights; ties lowest expected loss then test, mid, hold, low, high. Contested on UNDEC alternative or small margin. Preserve agent dissent. Optional preferred-extension display can be skipped with reason.

EVSI: shadow Gaussian belief else cohort approximation else unavailable; loss overpay + council underpay_weight*underpay. V(h)=base+clamped appraisal-policy battery arithmetic; included=yes EVSI0. Test variance from independent ALLOWANCE. Deterministic quadrature updates belief and calls unchanged assess/appraisal on hypothetical independent reading today; expected best loss, EVSI, decision-change probability. Zero variance0; nonnegative within tolerance; more noise reduces value. Counterfactual reading grid70..100 step2.5 reruns Tier A without recursive VoI analyst and reports actual change thresholds/amounts.

API manager POST /vehicles/{id}/council operation_id/kind/reading_id; GET latest by kind; GET /council/runs/{id}; POST feedback; GET/PUT /council/settings revisioned; POST vehicle council/stress-test audit only. GET vehicle evidence-requests manager/technician fresh sanitized. Store dealer-scoped council_run and council_feedback; fresh run ID referenced read-only in later accepted appraisal. Settings independent_test_cost/underpay_weight demo assumptions. COUNCIL_ENABLED=true, COUNCIL_TIER=A, COUNCIL_LLM=none, OLLAMA_URL, COUNCIL_LLM_MODEL, COUNCIL_LLM_TIMEOUT_S.

UI manager Council tab: verdict/advisory/stale, round agent cards with mandates/evidence/status/strikes, SVG argument map with primary text alternative, EVSI/cost/probability, counterfactuals/dissent, accept/different FEEDBACK only, stress report. Existing appraisal acceptance separate. Technician evidence requests in detail/capture no dollars; manager settings and actual counters. 390/768/1440 and axe.

C7 tests apps/api/tests/council: all schemes/CQs; known grounded graphs/chains/cycles/self/reinstatement/preferences; positive/negative verifier; >=30 JSON casebook incl sparse/stale/unknown/included/conflict/integrity/replacement/warranty/cohort/odo/scan/EVSI/ties. Hypothesis pinned DEV ONLY; determinism/order/idempotence/no writes/high-health-support/absence-nondiscount/menu/dollar properties. Date-shift/id-rename/unit metamorphic tests. Nine adversaries: Liar, Number inventor, Absence abuser, SOC smuggler, Context launderer, Sycophant, Filibuster1000, Injector, Menu breaker. Expected strikes and decision unchanged on every case. scripts/council/eval_council.py --n2000 --seed13: actual synthetic trajectory loss/regret/overpay/underpay/tests/spend/forbidden0/shuffle stability for fixedmid, qualityrule, Desk only, Seller only, full council; JSON/PNG labelled synthetic. redteam_report.py saved real counts. Browser run/debate/stress/feedback/stale/roles/axe.

C8 trial eligibility innovation/conflict/integrity; no mutation of evidence. Additive council-28 old high dashboard and council-29 BMS jump, demo provenance, count assertions checked. Tests recalibration/digiterror/corroboratedoutlier/reuse.

C10 docs/council README/agents/schemes/guardrails/casebook/RESULTS, methodology/scope/boundaries/README/env/ledger, PRD addendum, landing3cards, two-minute demo, pitch onepager. Research claims must be verified: arxiv2311.17371 and2509.05396, public Tekion2026 releases. No debate-accuracy/Tekion endorsement claims. All metrics from actually saved JSON.

C9 only after core passes: separately commit scoped AGENTS invariant amendment from full user brief (optional local own-machine LLM, never judge, verified outputs, none default). Ollama installed-API check, schemas/temp0/seed/version/digest/prompt hashes; mocked tests no real weights; optional narration verified against run else template. No model download. Actual local-LLM eval only if available, otherwise Not yet evaluated. Vercel Tier A always.

Checks each milestone: Ruff check/format apps/api scripts; pytest full and council; frontend format/type/build; all Playwright. From C7 execute2000 eval and redteam. Golden and runtime requirements unchanged; test count never decreases; no model/private data committed. Final report exact milestone/tests/metrics/G1–18 traceability/decisions/gaps/team commands, no question.
