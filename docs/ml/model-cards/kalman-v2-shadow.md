# Kalman v2 shadow tracker

Status: shadow. Config: kalman-config-v1. Runtime: original pure Python; no learned weights, external data or network calls. Provider: local-python. Each API result includes input record IDs, pack, UTC operation timestamp and config/rule version. New decision records retain that snapshot, while recommendation arithmetic uses interval-v1 only.

Purpose: provide a second, explicitly assumption-dependent view of confirmed comparable capacity readings. Same-pack and same-day grouping comes from the shared deterministic eligibility helper. The state combines health and a rate prior; robust innovations inflate measurement variance rather than dropping observations. Zero readings produces no health estimate. One reading cannot establish longitudinal rate evidence.

Evaluation: [executed synthetic backtest](../backtest.json), [figure](../backtest.png). The dataset generator deliberately uses different noise from the estimator, BMS jumps and transcription errors. See separate truth/noisy-observation metrics, count strata and jump slices. Real dealer and lab-cell evaluation have not been run. The nominal 95% band undercovers on the synthetic experiment; its label is conditional Bayesian credibility, not established real-world coverage.

Limits: Gaussian state/noise approximation; illustrative source error assumptions and process variance; weakly informative −2 pp/year rate prior; reported health is method-dependent. Old packs and incompatible methods cannot lend evidence. Display bounds clamp to 0–100 while raw intervals remain internal. An innovation flag is neither a fault diagnosis nor evidence exclusion. A probability below 80% is not failure risk or warranty eligibility.

Fallback: interval-v1 remains authoritative, independently of shadow availability. Set ML_SHADOW_ENABLED=false to disable new shadow computation/display. Existing accepted snapshots remain immutable. Sales and public buyer responses omit all shadow fields.

Promotion requires a separate real-dealer evaluation demonstrating coverage within ±5 percentage points of nominal, followed by an explicit reviewed product change. This implementation does not promote it.
