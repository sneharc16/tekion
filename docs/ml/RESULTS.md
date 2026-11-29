# Executed results

M1: 300 synthetic images; 240 held out; health-positive exact match 90.83%; SOC-trap false-health 0/100. See [saved evaluation](vision-eval.json). This is synthetic OCR evaluation, not real-photo validation.

Blur threshold 35 selected on the separate calibration split; saved held-out metrics rescore the recorded Laplacian values. Glare/exposure thresholds remain provisional.

[Checks](m1-checks.json): 157 backend tests, 3 local vision tests, 12 Chromium journeys. Scene classification, real photos, Linux/container validation, cohort and detectors: Not yet evaluated.

## M3 synthetic shadow backtest

[Saved JSON](backtest.json) · [figure](backtest.png). 2000 trajectories; 4924 next-reading opportunities. Each method scored 4858 after shared eligibility.

| Method | Truth coverage | Mean width (pp) | Centre error (pp) |
|---|---:|---:|---:|
| interval-v1 | 95.53% | 10.43 | 2.07 |
| kalman-v2 80% | 78.47% | 4.47 | 1.79 |
| kalman-v2 95% | 90.22% | 6.78 | 1.79 |

The nominal 95% shadow band undercovers on this synthetic generator. These numbers do not establish real-dealer calibration. Model promotion remains blocked on real dealer evaluation; no pricing/report method was changed. Real-dealer and optional lab-cell evaluation: Not yet evaluated.
