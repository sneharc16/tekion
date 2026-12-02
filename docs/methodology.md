# Methodology — interval-v1

Battery health means remaining usable capacity relative to the source's original/reference capacity, according to its measurement method. It is distinct from state of charge, charge limit, dashboard range and a warranty threshold. Drafts never affect calculations. Original percentages and units are retained; kilometers convert with 0.621371192237334 miles/km.

## Eligibility and comparability

Only confirmed current-pack health readings with a usable-capacity basis are eligible. Invalid physical values, malformed/future dates and unknown methods/reference categories are excluded. Pack replacement creates a separate segment; old-pack readings remain visible but never join the current trend. The latest eligible method/reference category is the primary group; incompatible observations stay in history with exclusion reasons.

BMS capacity estimates and measured usable energy are separate groups. Original usable capacity and documented replacement reference are separate categories. Legacy records without method/reference metadata default to BMS/original capacity for backward compatibility; their provenance remains demo or dealer-entered, not independently verified. Within a category, cross-OEM/tool comparability still requires dealer review. The application does not claim that identical labels from every diagnostic tool are equivalent.

Same-date values use a median, contributing at most one independent observation. The largest source allowance on that date is used. Exact duplicate test/image confirmation is rejected. Corrections preserve original raw evidence, supersede its eligibility and append an audit/amendment record. Exclusions retain the original and a manager reason. Neither amendments nor new readings rewrite accepted decisions or published reports.

## Deterministic estimate and trend

The interval centers on the latest date's median. Illustrative source allowances are ±1.5 percentage points for independent tests, ±2 for OEM diagnostics, ±3 for dashboard readings and ±4 for transcription. Age adds 2 points/year up to 8. Conflicts add 4 points. Intervals round outward and clamp to 0–100. These are product assumptions, not calibrated statistical coverage.

An adjacent increase above 4 points, absolute difference above 10 points, or same-day spread above 5 points requires review. Software events provide context but cannot clear a conflict. A high BMS value is not evidence of fraud. Readings older than 365 days are stale.

- Limited: fewer than two independent dates or any warning.
- Strong: at least four dates spanning a year, latest within 180 days, source allowances no greater than 2 points and no warnings.
- Moderate: otherwise, with at least two independent dates and no warnings.

Evidence quality is not independent verification. No readings means insufficient vehicle evidence. One reading gives an observation/interval with limited quality and no trend.

Trend requires at least three dates spanning 183 days without warnings. It uses the median pairwise slope for pairs at least 60 days apart, in percentage points/year. Conditional 12/24-month intervals continue that slope and add one uncertainty point/year. They do not estimate failure time or treat warranty expiry as end of life.

## Remaining usable life

A projection answers a different question from health: when the pack would cross an illustrative reference if the observed trend continued. It reuses the gated trend, so it needs the same three comparable dates spanning six months. With no trend the product says so instead of extrapolating from one number.

Thresholds are serviceability references, not manufacturer definitions: the dealer's pricing reference (manager view only), 80% and 70% illustrative capacity references. Crossing time is calculated from both ends of the current interval: the optimistic health bound gives the longest life, the pessimistic bound the shortest. Further distance uses the annual mileage observed across the eligible readings. Losses below 0.15 points/year are reported as no measurable loss rather than projected.

A projection is illustrative, is not a failure prediction or remaining-life guarantee, and does not establish warranty eligibility. It informs an appraisal and a buyer conversation; it does not change policy coefficients, and it never rewrites an accepted decision or published report.

## Appraisal policy

The initial demo policy uses 90% reference health, $125/point, a ±$1,500 cap and zero reserve. Managers can create immutable new policy versions with explicit coefficients/caps/reserve. These are dealer demo assumptions, not market-calibrated prices. The starting valuation and its effective date/provenance are separately saved.

Battery-inclusive starting values receive no further battery adjustment or reserve. Unknown inclusion blocks application. No usable evidence blocks a recommendation; limited/conflicting evidence recommends more evidence and requires a manager review reason to proceed with an available interval. Overrides require an amount and reason while retaining the original recommendation. Warranty headroom adds no dollar premium. Accepted decisions preserve the assessment, policy, inputs, actor and timestamp. Optimistic versions plus serialized transactions protect concurrent decisions.

## Warranty

Exact model/year/market rules are versioned in `app/warranty.py`; [source review](warranty-source-review.md) records the manufacturer documents and unresolved terms. Active rules cover US 2023 Ford Mustang Mach-E and Chevrolet Bolt EV/EUV. Hyundai Ioniq 5 is provisional; unsupported years stay unknown.

Time uses the documented original first-use/delivery basis. Mileage uses the original absolute odometer limit. Each limit is shown independently, whichever comes first; when only one input is missing, the affected limit stays unknown. Missing jurisdiction/transfer eligibility prevents applying both. A replacement does not restart coverage. Manufacturer claim determination and exclusions still apply; an estimated SOH interval is not a warranty test.

## Publication and exclusions

Reports are sanitized, immutable dealer-issued summaries, normally expiring 90 days after the assessment clock date. Web and PDF share the same snapshot. An integrity hash identifies that snapshot; it proves neither OEM verification nor scientific accuracy. Revocation cannot recall downloaded copies.

No fleet curve, NASA/CALCE training, inferred fast charging, lifetime climate history, universal resale premium, universal 70% failure point or exact remaining lifetime is claimed. EPA range is original rated range only. NHTSA recalls are model context only.

The Nov 28 upstream import adds long-horizon crossing scenarios beyond the original brief's 12/24-month scenarios. This is an inherited scope expansion, not a validated remaining-life model. The 80/70 reference levels have no universal retail or warranty meaning. Uncertainty in the trend itself is not calibrated; the displayed crossing interval only propagates the current health bounds. Revisit this feature in the next product discussion.

## Private image integrity review (image-integrity-v1)

Uploads are orientation-normalized and fingerprinted with 64-bit dHash and aHash before RGB JPEG storage. dHash Hamming distance at most 6 (configurable) raises a possible-reuse review when same-dealer evidence belongs to another vehicle, or another test date for the same vehicle. It is not proof of fraud. Hashes can collide on simple or similar images. The confirmation transaction rechecks current references; cross-vehicle reuse requires a manager and a meaningful reason of at least 10 characters. The flags and reason remain on the confirmed record, outside sales summaries and public report allowlists. Same-vehicle, different-date matches are advisory; exact duplicate-test checks continue to apply.

Only EXIF DateTimeOriginal is retained, as camera-local time with an explicitly unknown timezone. GPS, maker notes and serial identifiers are discarded from stored images and metadata. More than one calendar day before the declared test date or more than 30 days after it raises a review signal; missing EXIF is neutral. A valid VIN check digit does not verify a vehicle. A valid detected VIN differing from the record blocks the draft and confirmation; an invalid check digit warns the reviewer rather than asserting a mismatch.

EV-2427 / vision-27 is an additive, clearly synthetic VIN capture example. Its check-digit-valid SYNTH-prefixed VIN and sample label do not represent a manufacturer-assigned identity.

## Bayesian shadow tracker (kalman-v2-shadow, kalman-config-v1)

The decision engine remains interval-v1. Its eligibility, chronological ordering, latest compatible method/reference selection and same-day median grouping now live in the shared `eligible_points` helper; the frozen pre-ML golden tests remain byte-identical. No health, pricing or remaining-life arithmetic was changed. Only confirmed, physically valid, current-pack capacity readings enter either method. Same-day observation noise uses the most conservative source allowance. Shadow innovations never exclude evidence.

The shadow state is health in percentage points and rate in percentage points/year. The transition is F=[[1,dt],[0,1]], with Q=q_r[[dt³/3,dt²/2],[dt²/2,dt]]+diag(q_h·dt,0), q_r=0.25, q_h=0.05. Observation variance is (source allowance/2)²; this is an assumption, not an estimated error distribution. A documented pack start preceding the first observation initializes health at N(100,3²); otherwise initialization is centered on that first observation with variance R+25. The rate prior is N(−2,2²). Joseph-form covariance updates preserve numerical stability. An absolute standardized innovation above 3 raises a private flag and inflates R by (|z|/3)², retaining the observation.

The estimate advances to the configured assessment date. Displayed means and 80%/95% credible bands are bounded to 0–100; raw values and covariance remain in the staff-only result. Fewer than two independent dates is labelled “prior only” for rate evidence. Zero eligible readings returns no health numbers. A Gaussian two-year predictive probability below the illustrative 80% reference is model context, not failure risk or warranty eligibility. The bands are conditional on priors/noise assumptions; nominal labels do not establish empirical coverage.

Manager and technician workspaces show the shadow comparison. Sales/public schemas omit it. New manager decisions retain a shadow snapshot for audit, but the deterministic appraisal arithmetic never reads it. `ML_SHADOW_ENABLED=false` disables calculation/display for new requests. Accepted decisions are not rewritten.

The executed walk-forward evaluation is in docs/ml/backtest.json and backtest.png: 2,000 seeded synthetic trajectories, 4,924 next-reading opportunities, 4,858 scored by each method after existing eligibility checks. It uses parametric degradation, Student-t source noise, occasional positive BMS jumps and digit-transcription errors. Results against true synthetic health and noisy observations, evidence-count strata and jump-trajectory slices are reported separately. No BLAST, real-dealer or lab-cell validation is claimed. Invalid source values stay subject to existing exclusions rather than being silently corrected.

**Promotion gate:** kalman-v2 may only be proposed as a decision method after evaluation on real dealer readings demonstrates empirical coverage within ±5 percentage points of nominal, with reviewed source/method and pack-segment handling. That prerequisite is not met here. This build keeps it in shadow.

## cohort-v1: illustrative physics context

The staff-only cohort card uses an actually generated BLAST-Lite 1.1.3 table, not a fleet-average health estimate. Four cell proxies × four ambient climates × three mileage bands × two duty profiles produced 96 simulations. The displayed p10–p90 spread comes from two duty scenarios and is not calibrated coverage. Every current vehicle chemistry mapping is explicitly an unverified generic NMC proxy. Dealer climate is a labelled scenario assumption, never inferred lifetime exposure. Unknown pack age gives no modeled band; replacement packs do not inherit vehicle age.

The offline builder records input hashes, climate retrieval, raw extrema, bounded monotone-envelope adjustments and achieved EFCs. It uses 365-day hourly temperature inputs rather than BLAST 1.1.3's 360-day helper, and does not use sample-index-resized distribution output as physical time. The two profiles use illustrative 150/300 miles per EFC. See `ml/model-cards/cohort-v1.md` and `ml/cohort-build.json` for limitations.

Latest eligible evidence is compared with the scenario band widened by its source allowance, as an advisory expectation check only. Cold-start vehicles retain “Insufficient vehicle evidence” in assessment, appraisal and reports. No cohort data enters buyer payloads. The published Geotab aggregate is separately attributed, not a dataset used to train this vehicle's estimator.

The new default synthetic backtest uses cohort curves when present. The earlier parametric run remains in `ml/backtest-parametric.json`; `ml/backtest.json` identifies the current generator and artifact fingerprint. Both are synthetic internal-consistency experiments. Nominal shadow coverage is not real-world calibration, and promotion still requires real dealer validation within five percentage points of nominal coverage.

## Scan-log proposals

The final stable reported-SOH window uses 3–10 consecutive nonmissing rows with at most 0.5 pp spread. Its median is a proposal for one observation; sample count does not increase independent evidence quality. Charge/SOC-labelled columns cannot map to SOH, even through manual mapping. CSV parsing never evaluates formulas. Date/unit omissions remain visible. The source label uses interval-v1's unchanged ±4 fallback allowance. Reusing a confirmed log is a duplicate, not a second independent test.

SOC-derived session energy needs at least 30 points of monotonic SOC increase and a monotonic cumulative-energy counter. It remains an energy illustration with measurement/charging-loss limitations, never SOH without a reviewed variant reference; that reference table is deliberately empty. At-rest current and cell/temperature spread thresholds are illustrative review rules in config. Private flags survive confirmation and stay out of buyer payloads. See the scan-log model card for storage, assumptions and current format limits.

## Model ledger and assist audit

Sources & settings lists eleven rule/model components with availability, license, data, limitations and fallback. Metrics come from executed saved JSON, compacted by `scripts/ml/build_ledger.py`; not-installed capabilities say so. Evaluation performance and runtime provider availability are separate. The ledger can read team service health in live mode with a two-second timeout; fixture mode never calls it.

Drafts freeze the referenced vision/log candidate, provider and model/rule metadata. Confirmation records per-field equality against those proposals; subsequent analyses do not change the saved comparison. Manager dashboard counts stored proposals, kept/edited confirmed fields, charge traps and unique draft/reading integrity flags. These are operational counts, not model accuracy or independent-test counts. The existing deterministic method stays authoritative.

Buyer reports disclose only “Manual entry”, “Photo, reviewed by staff” or “Scan-tool log, reviewed by staff” per newly confirmed reading. Legacy readings may have no capture label. Raw logs/images, provider/model metadata, flags, internal estimates and prices are absent from the public allowlist. Web and PDF use the same saved version; later evidence does not rewrite it.

## Synthetic CPU prototype (owner-approved scope alternative)

Original watermarked renderer draws seven scene types and three conventional warning glyphs. CPU ridge heads classify coarse RGB/edge scene features and contrast-normalized crop features; contour heuristics propose regions. Fixed regularization is a design assumption, not a statistically optimized guarantee. Different seeds separate train/test draws, but the renderer/layout/symbol family is shared, so saved accuracy is synthetic-domain only. No real-photo validation or EV warning safety claim exists. Scores rank proposals and are not calibrated probabilities.

Scene hints cannot establish SOH. Odometer text comes from actual cropped RapidOCR and may be missing/wrong; the saved exact-match result includes those failures. Flags carry synthetic disclosure, remain private and never change eligibility automatically. Model heads are off by default, hash-checked and versioned. This alternative supersedes GPU/dataset prerequisites for the current prototype round, not the frozen decision engine or future real-world validation gates. See `ml/synthetic-prototype-eval.json` and `ml/model-cards/synthetic-cpu-prototype.md`.
