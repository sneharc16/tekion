# Five-minute Intelligence demonstration

**AI proposes. Evidence decides. A person confirms.** All inventory and sample screens are synthetic. Present as an independent Tek-Qubit concept, not a Tekion integration or independent certification.

## Before presenting

Run `./scripts/start.sh`, use the fixed Nov 16, 2026 demo clock and prepare local inprocess OCR per README. Local boxes require RapidOCR; native text-only fallback gives fields without invented boxes. For a team-hosted service, wake it and verify `/healthz` plus one application upload. Real scene/detector models are not installed in this build. Use a fresh disposable demo database for a repeated performance; do not reset or delete working records. Review [handoff](ml/HANDOFF.md) first.

Samples: `data/seed/sample-charge.png`, `sample-health.png`, `sample-vin.png`, `logs/health-session.csv`. Sample health is 92%, Nov 16, 2026, 28,500 mi; check vehicle EV-2401's current reading history before use. Repeated confirmation of the same test is deliberately rejected. Do not change dates/values solely to defeat that guard.

## Storyboard

**0:00–0:40 — The problem and the charge trap.** Sign in as technician, open EV-2401 and Add reading. Upload `sample-charge.png`, choose **Extract with configured OCR**. Show the amber **Charge, not health** field and text alternative. Charge is energy available now; health is remaining usable capacity relative to a reference. No reading was created.

**0:40–1:35 — One photo, reviewed evidence.** Upload `sample-health.png`, extract, point to actual OCR boxes over health/date/mileage and use each value. Confirm source, method, reference and pack in the editable form. Choose **Confirm and add to Timeline**, then **Open updated appraisal**. Show the new point and the separate last observation/estimated interval. The deterministic assessment changes only after confirmation and survives refresh.

**1:35–2:15 — Reused evidence is visible.** On another vehicle, upload that same health sample. Match context identifies the other stock/date. A technician cannot override cross-vehicle reuse. Sign in as manager to show the required reason, then leave this deliberate misuse unconfirmed; do not add a false demo reading merely to exercise the override. Manager override behavior is covered by automated tests.

**2:15–3:15 — Know what is measured and what is modeled.** Return to the original vehicle as manager. Compare the decision interval with **Shadow model · not used for pricing or reports**; show 80/95% bands, conditional probability and uncertainty. Show cohort context and its unverified chemistry/assumed-climate wording. Geotab is a separate published fleet aggregate. Briefly contrast cold start `/vehicles/2` and conflict `/vehicles/3`: no reading is not a bad battery; a surprising value needs review. Pack replacement `/vehicles/4` splits history.

**3:15–3:45 — Inspect the ledger.** Open Sources & settings → Models. Show actual synthetic evaluation labels and missing scene/detector models. Explain that saved synthetic OCR results include SOC false-health 0/100, while real-photo performance remains Not yet evaluated. Show actual assist counts, which depend on what was done in this database; do not promise a fixed acceptance percentage.

**3:45–5:00 — Complete the handoff.** Return to the original vehicle, review the dealer policy and base-value battery-inclusion status, accept the appraisal through the existing manager action, preview and publish the report. Open the public version and download its PDF. The reading says **Photo, reviewed by staff**; model scores, internal flags and prices are absent. QR resolves this exact version. New evidence requires a new report; a revoked version shows its status. A localhost QR opens only on this computer; use the team's reachable configured PUBLIC_BASE_URL for a phone demo.

## Alternate evidence input

Capture → Import scan-tool log → select `logs/health-session.csv` → review stable SOH, units and energy caveats → Use as draft values → normal editable confirmation. The scan-log browser journey publishes and verifies **Scan-tool log, reviewed by staff**. An energy illustration is never converted to health without a reviewed capacity denominator.

## Recovery and limits

If extraction is unavailable, retain the image and demonstrate manual entry with that status visible. Do not label fixtures live inference. Do not retry by inventing fields when date/odometer/VIN checks fail. Dealer-specific history may differ from a fresh seed; inspect the actual warning and choose a legitimate unused test. No live external booking, messaging, automatic price change or deployment occurs in this demonstration.

## Synthetic CPU prototype segment (owner-approved alternative)

Launch with `./scripts/start.sh --synthetic-prototype` after building the artifact. Upload `data/seed/prototype/instrument_cluster.jpg`; show the synthetic-trained scene hint, dashed region boxes and matching textual list. No health reading is proposed from cluster mileage or charge. Odometer OCR has limited synthetic exact-match performance: inspect the original and enter it manually if uncertain. Upload `charge_screen.jpg` to show the charge guard, then `diagnostic_screen.jpg` to use ordinary reviewed health fields. Sources & settings shows the prototype's actual synthetic metrics only when its installed hash matches the evaluated artifact. Do not call the drawings real photos, the learned heads RF-DETR, or the scores real-world accuracy.
