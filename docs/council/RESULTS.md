# Council results

- Deterministic core checks: [Build 1 checks](build1-checks.json)
- Test-value/counterfactual timing: [Build 2 scenarios](build2-scenarios.json)
- Full review with 13 hypothetical reruns: 26 synthetic seed cases; max 151.24 ms, median 122.81 ms on local Python 3.13. These are local timing observations only.
- Decision quality against offer baselines: **Not yet evaluated**.
- Across 26 synthetic cases, the verifier struck all 182 injected arguments. The recommended action matched the baseline in every comparison. [Per-adversary results](redteam.json)
- Tier B/LLM: **Not applicable; removed from scope**.
- Dealer regret, pricing quality, real test costs and real-world calibration: **Not evaluated**.

Timing validates only execution on these synthetic scenarios. It does not establish appraisal quality or dealership outcomes.

## Reproducing the verifier check

From the repository root, run `.venv/bin/python scripts/council/redteam_report.py`. The script reads the frozen engine scenarios, runs each case once as a baseline, then reruns it separately for each of seven invalid arguments. It writes per-adversary counts to [redteam.json](redteam.json). Decision stability compares action IDs.

The golden inputs contain no charge, cohort or shadow facts of the types targeted by those three adversaries. Their arguments were rejected for missing premises (G14). Direct tests of G4, G6 and G7 are listed in the [guardrail table](guardrails.md). The broader casebook and synthetic appraisal-loss comparison remain outstanding.
