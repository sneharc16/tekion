# cohort-v1 · staff-only scenario context

Generated with BLAST-Lite 1.1.3: 96 actual simulations, four cell-model proxies, four ambient climates, three mileage bands and two illustrative duty profiles. The 48-row artifact contains monthly p10/p50/p90 values through 180 months. These percentiles summarize two scenario curves; they are not a population confidence interval. No chemistry mapping has manufacturer verification: every vehicle displays “unverified proxy”.

Inputs and provenance: `ml/cohort/inputs.json`; execution and achieved cycle throughput: `docs/ml/cohort-build.json`; runtime artifact: `apps/api/app/ml/artifacts/cohort_v1.json`. Runtime uses only pure Python lookup/interpolation. The artifact is below 300 KB. Package code and large model weights are not embedded.

Ambient temperature is a pack-temperature proxy. Dealer location does not establish climate history. Thermal management, charging history, pack design and suppliers are unknown. Small/large duty profiles assume 150/300 miles per equivalent full cycle; these are neither EPA range values nor vehicle facts. Hourly resampling changes throughput, which is separately recorded. BLAST 1.1.3's helper resamples 360 days; this builder explicitly preserves 365 days. Monthly outputs are bounded with a monotone envelope; execution records raw extrema and changed-month counts. Fifteen-year extrapolation exceeds underlying short laboratory experiments.

Age comes from current pack start or original in-service date; missing age produces no band. Unknown annual mileage uses a labelled 12,000-mile scenario. Comparisons widen the scenario band by the deterministic source allowance; they do not change evidence eligibility or pricing. Cold-start context does not fill measured health. Sales and public reports never receive cohort fields.

Evaluation: scenario build/lookup consistency tested; real dealer calibration **Not yet evaluated**. The separate synthetic backtest uses these curves as simulated ground truth, not validation of their real-world accuracy. See `backtest.json` and `RESULTS.md`. Model outputs must remain staff context.
