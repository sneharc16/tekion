# VoltVault Intelligence

**AI proposes. Evidence decides. A person confirms.**

Let's Crack It! · Tekion Tek-Qubit: Women of Impact 2026 · Sustainability · EV Trade-In Battery Health Estimator. Independent hackathon concept; synthetic demo inventory; no Tekion endorsement or private integration.

## Problem

Battery evidence reaches a dealership as photos, scan-tool logs and disconnected observations. Manual transcription is slow. Charge can be mistaken for health, and the wrong screenshot can follow a vehicle into an appraisal. Buyers need a readable account of what was actually observed, with its limitations.

## What the product does

**Capture:** VoltLens uses real local OCR to propose labelled fields and image locations. Scan logs offer another reviewable input. A technician checks and confirms each observation.

**Review:** Shared rules separate charge from health. Image similarity, VIN and capture-time checks highlight inconsistencies; manager-only review governs cross-vehicle reuse. Flags do not establish fraud.

**Interpret:** The deterministic decision method remains authoritative. A Bayesian shadow estimate and BLAST-Lite scenario band show private context and uncertainty. Missing evidence never becomes a measured health score.

**Handoff:** Confirmed readings update the pack-aware Timeline, then the manager's appraisal and a versioned dealer-issued buyer report. The buyer sees reviewed capture methods, never internal ML or pricing details.

## What was measured

- Synthetic photo evaluation: **90.83% health-positive exact match**, **0 false-health results in 100 charge-only cases**; 300 images total with a 240-image held-out split. [Executed JSON](../ml/vision-eval.json).
- Physics artifact: **96 completed BLAST-Lite simulations**, zero failed cases; scenario spread is not population calibration. [Build JSON](../ml/cohort-build.json).
- Cohort-generated synthetic backtest: nominal 80% and 95% shadow intervals covered **73.10% and 88.07%** of truth. They undercover and remain in shadow. [Backtest JSON](../ml/backtest.json).

These numbers are synthetic/internal consistency results, not real-world model validation. No resale uplift, carbon savings or manufacturer certification is claimed.

## Governance and next steps

Models cannot confirm, exclude, price or publish. Dealer scope, role allowlists, immutable snapshots and frozen reviewed proposals preserve accountability. Main API dependencies stay light; images stay on the team's infrastructure; no paid AI or LLM is required.

Next acceptance work: scene export and real-photo evaluation, licensed detector data/GPU training, Linux/container execution and target-host deployment. Real-dealer calibration precedes any proposal to promote the shadow method. [Acceptance matrix](../prd-addendum-intelligence.md) · [Team handoff](../ml/HANDOFF.md).
