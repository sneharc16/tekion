# Executed results

M1: 300 synthetic images; 240 held out; health-positive exact match 90.83%; SOC-trap false-health 0/100. See [saved evaluation](vision-eval.json). This is synthetic OCR evaluation, not real-photo validation.

Blur threshold 35 selected on the separate calibration split; saved held-out metrics rescore the recorded Laplacian values. Glare/exposure thresholds remain provisional.

[Checks](m1-checks.json): 157 backend tests, 3 local vision tests, 12 Chromium journeys. Scene classification, real photos, Linux/container validation, shadow/cohort and detectors: Not yet evaluated.
