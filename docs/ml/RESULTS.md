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

## M5–M8 workflow acceptance

- M5: 190 backend, 4 local vision, 15 browser checks ([JSON](m5-checks.json)). Detector precision/recall/mileage accuracy and raw TRODO conversion: **Not yet evaluated / pending data inspection**. Synthetic metric-unit tests are not detector performance.
- M6: 203 backend, 16 browser checks ([JSON](m6-checks.json)). Vendor scan-export interoperability: **Not yet evaluated**; fixtures are synthetic CSV.
- M7: 208 backend, 17 browser checks ([JSON](m7-checks.json)). Manual PDF: two pages, snapshot values/capture/QR verified ([JSON](manual-report-verification.json)). Scan-history PDF: three pages, five readings/one capture label verified ([JSON](scan-report-verification.json)). These URLs refer to disposable test servers.
- M8: 208 backend, 4 local vision and 17 browser checks, zero browser skips ([JSON](m8-checks.json)). The Intelligence section was inspected at 390/768/1440 px; scoped axe scans passed after a contrast correction. No new accuracy benchmark was run in M8.

Still **Not yet evaluated**: real-photo OCR/scene/quality, real-dealer or optional lab-cell calibration, trained odometer/lamp performance, target Linux container, hosted inference latency and physical-phone acceptance. Scene encoder/text artifacts are pending. All synthetic measurements above remain explicitly synthetic; counts of simulations or passing software tests are not scientific validation.

## Owner-approved CPU synthetic prototype

[Executed evaluation](synthetic-prototype-eval.json): 840 training scenes, 800 additional training glyph crops, 280 held-out scenes. Scene classification 99.64%; combined region mAP50 89.11%; odometer exact match (including unit) 45% on 20 images; SOC false-health 0/40. Per-class detection counts/precision/recall are in the JSON. All draws use the same original renderer with separate random seeds, so these scores are **synthetic-domain prototype results only**. They do not replace real-photo validation. Original OpenCLIP/RF-DETR export and real datasets are deferred from this prototype's acceptance by the owner's instruction; no performance is claimed for those components.
