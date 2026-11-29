# Executed results

M1: 300 synthetic images; 240 held out; health-positive exact match 90.83%; SOC-trap false-health 0/100. See [saved evaluation](vision-eval.json). This is synthetic OCR evaluation, not real-photo validation.

Blur threshold 35 selected on the separate calibration split; saved held-out metrics rescore the recorded Laplacian values. Glare/exposure thresholds remain provisional.

[Checks](m1-checks.json): 157 backend tests, 3 local vision tests, 12 Chromium journeys. Scene classification, real photos, Linux/container validation, detectors: Not yet evaluated.

## M3 synthetic shadow backtest

[Saved parametric JSON](backtest-parametric.json) · [figure](backtest-parametric.png). 2000 trajectories; 4924 next-reading opportunities. Each method scored 4858 after shared eligibility.

| Method | Truth coverage | Mean width (pp) | Centre error (pp) |
|---|---:|---:|---:|
| interval-v1 | 95.53% | 10.43 | 2.07 |
| kalman-v2 80% | 78.47% | 4.47 | 1.79 |
| kalman-v2 95% | 90.22% | 6.78 | 1.79 |

The nominal 95% shadow band undercovers on this synthetic generator. These numbers do not establish real-dealer calibration. Model promotion remains blocked on real dealer evaluation; no pricing/report method was changed. Real-dealer and optional lab-cell evaluation: Not yet evaluated.

## M4 cohort simulations and synthetic backtest

[Build record](cohort-build.json): 96 completed simulations, zero failed cases, 48 runtime rows. [Installed offline environment](cohort-environment.json). These are scenario outputs, not accuracy measurements.

[Current saved backtest](backtest.json) · [figure](backtest.png): 2,000 synthetic trajectories generated from cohort-v1 p50 scenario curves.

| Method | Truth coverage | Mean width (pp) | Centre error (pp) |
|---|---:|---:|---:|
| interval-v1 | 88.61% | 10.39 | 2.78 |
| kalman-v2 80% | 73.10% | 4.41 | 1.84 |
| kalman-v2 95% | 88.07% | 6.65 | 1.84 |

Both nominal shadow bands undercover. Do not promote them to pricing or reports. Real-dealer coverage, scene classification and trained detector metrics remain **Not yet evaluated**.
