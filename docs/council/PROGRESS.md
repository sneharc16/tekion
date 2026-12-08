# Council progress — four-build owner scope

## Build 1 — complete
Frozen fact casefiles, stakeholder agents and schemes, verifier, grounded judge and bounded protocol. Commit 9cb5607.

## Build 2 — complete
Value-of-information, hypothetical reruns, reading trials and additive synthetic cases. Commit f0b2144.

## Build 3 — complete as a prototype
Manager Council tab in the existing vehicle flow, argument list/map, test scenarios, trial summaries, local feedback label and sales response filtering. Commit 7ab57ea. Technician request is included only for limited evidence.

## Build 4 — documentation and validation complete; research-scale evaluation deferred
Final check results are in final-build-checks.json. Manager and sales browser flows pass. Technician request sanitization is covered by backend allowlist tests; the existing SPA role picker did not support the attempted sales-to-technician switch journey. Full 30-case casebook, adversarial unchanged rate, synthetic regret simulation and real dealer evaluation remain Not yet evaluated.

### Decisions taken without asking
No Council HTTP endpoint family, server-side run history, settings writes or audit feedback. Feedback uses localStorage and is labelled. No optional LLM or paid service. Existing human appraisal/report actions remain the only state-changing actions. No push, deploy, reset, or working data deletion.

### Known gaps
Technician browser journey, full casebook and evaluation scripts/results remain. This is an explicit prototype scope and must not be presented as completion of those research deliverables.

## Dec 9 final verification

After Build 4 docs, corrected the technician allowlist fixture and reran the full backend suite: 283 passed; 26 golden cases included; one pre-existing Starlette/AnyIO deprecation warning. Ruff check/format, frontend Prettier, TypeScript typecheck and Vite production build passed. Focused Council browser checks: manager view (axe and 1440/768/390 overflow checks) and sales privacy: 2 passed. Full browser suite and technician browser role switch were not run/passed in this final checkpoint. Exact record: final-build-checks.json.

The requested 30-case Council casebook, synthetic decision regret evaluation and red-team unchanged-rate report remain unimplemented; see RESULTS.md.

## Synthetic verifier report and full-suite rerun

Added a repeatable report over the 26 frozen engine scenarios. All seven adversaries ran independently against each baseline. All 182 arguments were struck and the recommended action stayed the same in every run. The [results and reproduction command](RESULTS.md) explain where missing premises limited guardrail coverage.

Ruff lint and format, frontend formatting, TypeScript and the production build passed. The backend suite passed 283 tests. The Council and vision suites together passed 76 tests, including Council tests already counted in the backend total. Chromium passed all 20 journeys with synthetic models enabled and no skips. [Check record](final-build-checks.json)

The 30-case casebook, decision-regret simulation, real dealer evaluation and dedicated technician browser journey remain open.
