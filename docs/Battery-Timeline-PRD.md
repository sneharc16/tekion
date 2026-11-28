# Battery Timeline
## Product Requirements Document

Battery Timeline · Tek-Qubit concept

**Service evidence → Battery Timeline → Appraisal decision → Buyer report**

A product and engineering record of the working hackathon application, its requirements, implementation choices, safeguards and remaining acceptance work.

**Version:** 1.0 · **Prepared:** Nov 17, 2026

**Implementation baseline:** GitHub commit `2ab252f3a10763db49fdc055654fcc3a3e72dbcf`, branch `main`.

**Repository:** [sneharc16/tekion](https://github.com/sneharc16/tekion)

**Audience:** Project owner, hackathon reviewers, product reviewers, designers and engineers continuing the build.

**Operating context:** US dealership demonstration; synthetic Northline Motors inventory; USD and miles; fixed demo assessment date Nov 16, 2026.

**Positioning:** An independent Tek-Qubit hackathon concept inspired by Tekion's publicly described automotive retail workflows. It is not an official Tekion product, private-system integration, manufacturer certification or production deployment.

**Reading guide:** Built behavior is distinguished from product hypotheses, unverified operating assumptions, deferred features and future requirements. The approximately 99% completion estimate describes the local demonstration scope, not production readiness or a formal acceptance score.

<!-- pagebreak -->
# 02 Executive summary and document control

Battery Timeline connects a technician's battery reading to a used-car manager's appraisal and a buyer's evidence report. The central product decision is to retain useful service evidence over time and carry it through one vehicle record. The application opens on an actionable EV queue rather than an executive dashboard or chatbot.

The working implementation includes a React/TypeScript interface, a Python/FastAPI backend, persistent SQLite records, optional PostgreSQL, local image storage, explicit migrations, deterministic calculations, real configured OCR, versioned decisions and privacy-filtered public reports. A confirmed reading survives refresh and changes the current assessment. An already accepted decision or published report retains its original snapshot.

**Delivered demonstration:** 26 synthetic vehicles, role-specific staff sessions, manual/photo capture, pack-aware history, limited/moderate/strong evidence labels, conditional trend scenarios, exact-year warranty rules, an illustrative dealer pricing policy, acceptance/override records, report publication/revocation, QR and PDF. Live public-data adapters have separate fixture, live, cached and unavailable states.

**Latest design decision:** The owner's three reference screenshots replaced the earlier dark-sidebar direction with a light desktop workspace, teal selection and health cards, quiet surfaces and mobile bottom navigation. Banking content, third-party branding and decorative financial widgets were not imported.

**Evidence baseline:** The recorded checks include 37 backend tests on SQLite and PostgreSQL 18.6, 10 Chromium browser journeys after the refresh, one WebKit touch journey, seven automated accessibility scans, production build and PDF checks. These are engineering checks on the demonstration environment; they do not establish market value accuracy or OEM measurement validity.

This PRD consolidates the supplied master brief, inspected source and saved verification artifacts. It does not invent customer interviews, a commercial pilot, official hackathon scoring rules or integration access. Future updates should identify the new code commit, changed requirements and new verification evidence. Earlier source documentation remains available in `docs/` for historical context.

<!-- pagebreak -->
# 03 Contents

- [04 Problem statement](#04-problem-statement) — page 4
- [05 Company and hackathon context](#05-company-and-hackathon-context) — page 5
- [06 Product strategy and differentiation hypothesis](#06-product-strategy-and-differentiation-hypothesis) — page 6
- [07 Users, permissions and jobs to be done](#07-users-permissions-and-jobs-to-be-done) — page 7
- [08 End-to-end journey and handoff](#08-end-to-end-journey-and-handoff) — page 8
- [09 Scope and delivery status](#09-scope-and-delivery-status) — page 9
- [10 Success measures and validation plan](#10-success-measures-and-validation-plan) — page 10
- [11 Information architecture and operational states](#11-information-architecture-and-operational-states) — page 11
- [12 Desktop work queue design](#12-desktop-work-queue-design) — page 12
- [13 Work queue requirements and filtering](#13-work-queue-requirements-and-filtering) — page 13
- [14 Vehicle workspace and health summary](#14-vehicle-workspace-and-health-summary) — page 14
- [15 Timeline and evidence presentation](#15-timeline-and-evidence-presentation) — page 15
- [16 Mobile service capture design](#16-mobile-service-capture-design) — page 16
- [17 Capture validation and review rules](#17-capture-validation-and-review-rules) — page 17
- [18 Image upload, OCR and provider boundaries](#18-image-upload-ocr-and-provider-boundaries) — page 18
- [19 Evidence lifecycle, amendments and provenance](#19-evidence-lifecycle-amendments-and-provenance) — page 19
- [20 Battery terminology and measurement model](#20-battery-terminology-and-measurement-model) — page 20
- [21 Assessment eligibility and comparability](#21-assessment-eligibility-and-comparability) — page 21
- [22 Deterministic interval calculation](#22-deterministic-interval-calculation) — page 22
- [23 Evidence quality, trend and conditional scenarios](#23-evidence-quality-trend-and-conditional-scenarios) — page 23
- [24 Pack segments and service context](#24-pack-segments-and-service-context) — page 24
- [25 Warranty registry and supported combinations](#25-warranty-registry-and-supported-combinations) — page 25
- [26 Warranty application and headroom calculation](#26-warranty-application-and-headroom-calculation) — page 26
- [27 Starting value and battery adjustment policy](#27-starting-value-and-battery-adjustment-policy) — page 27
- [28 Appraisal acceptance, overrides and audit](#28-appraisal-acceptance-overrides-and-audit) — page 28
- [29 Buyer report experience](#29-buyer-report-experience) — page 29
- [30 Publication, privacy, QR and PDF](#30-publication-privacy-qr-and-pdf) — page 30
- [31 Vehicle identity and recall context](#31-vehicle-identity-and-recall-context) — page 31
- [32 EPA matching, cache behavior and source integrity](#32-epa-matching-cache-behavior-and-source-integrity) — page 32
- [33 System architecture and implementation choices](#33-system-architecture-and-implementation-choices) — page 33
- [34 Data model and contract coverage](#34-data-model-and-contract-coverage) — page 34
- [35 Read APIs and response boundaries](#35-read-apis-and-response-boundaries) — page 35
- [36 Mutation APIs and operation contracts](#36-mutation-apis-and-operation-contracts) — page 36
- [37 Authentication, tenancy and privacy controls](#37-authentication-tenancy-and-privacy-controls) — page 37
- [38 Transactions, concurrency and failure recovery](#38-transactions-concurrency-and-failure-recovery) — page 38
- [39 Visual system and reference decisions](#39-visual-system-and-reference-decisions) — page 39
- [40 Accessibility, responsive behavior and state quality](#40-accessibility-responsive-behavior-and-state-quality) — page 40
- [41 Seed inventory and demonstration scenarios](#41-seed-inventory-and-demonstration-scenarios) — page 41
- [42 Domain and API verification coverage](#42-domain-and-api-verification-coverage) — page 42
- [43 Browser, visual and environment verification](#43-browser-visual-and-environment-verification) — page 43
- [44 Setup, configuration and operating instructions](#44-setup-configuration-and-operating-instructions) — page 44
- [45 Four-minute demonstration and pitch](#45-four-minute-demonstration-and-pitch) — page 45
- [46 Gap register and unresolved risks](#46-gap-register-and-unresolved-risks) — page 46
- [47 Roadmap and prioritized backlog](#47-roadmap-and-prioritized-backlog) — page 47
- [48 Requirements traceability and acceptance summary](#48-requirements-traceability-and-acceptance-summary) — page 48
- [49 Sources and implementation evidence](#49-sources-and-implementation-evidence) — page 49
- [50 Glossary and continuation handoff](#50-glossary-and-continuation-handoff) — page 50

<!-- pagebreak -->
# 04 Problem statement

**Problem:** At an EV trade-in, a dealership may have useful battery information scattered across service visits, diagnostic screens, attachments and staff notes. An appraiser needs to decide what that evidence means now, which pack it describes, how current it is and whether any battery-specific pricing adjustment is justified. Re-entering a number without its history or measurement context can make that decision harder to explain.

This is the project's problem hypothesis, supplied by the implementation brief. No dealership field study was conducted during the build, so the PRD does not claim a measured industry-wide frequency, loss amount or productivity baseline.

The difficult part is not displaying a percentage. A screen labeled “Battery 80%” can show charge, not remaining usable capacity. A replacement pack breaks continuity with the original pack. Two readings may use different reference capacities. A recent high value may conflict with earlier evidence. An apparently favorable warranty may depend on unknown first-use dates, transfer conditions or jurisdiction. A starting appraisal may already include battery condition.

The operational consequence is an evidence handoff problem. Technicians need a short capture task; appraisers need a coherent explanation; sales staff need a shareable summary; buyers need understandable information without internal pricing or customer records. These roles have different permissions and different tolerance for detail.

**Target outcome:** A newly confirmed service reading should become a dated, sourced observation in the correct pack history, inform a deterministic assessment, support an explicitly approved appraisal and appear in a new dealer-issued buyer report without being typed again.

**Problem boundaries:** Missing evidence is not proof of a bad battery. An interval is not an independently verified diagnosis. A warranty threshold is not a universal failure point. The application supports a manager's decision; it does not make a manufacturer claim determination or replace a general vehicle valuation system.

Acceptance therefore requires traceability, safe interpretation and continuity as well as a usable interface. A polished static screen with invented values would not solve the problem.

<!-- pagebreak -->
# 05 Company and hackathon context

**Selected company context:** Tekion. **Hackathon name in the owner's brief:** Tek-Qubit. **Project name:** Battery Timeline. **Selected problem area:** EV battery evidence continuity from dealership service to trade-in appraisal and buyer disclosure.

The owner supplied this combination as the implementation context. No separate official challenge statement, organizer rulebook, submission category, deadline or judging rubric was provided or verified. “EV battery evidence and appraisal” is the project's chosen problem area, not a claim that an organizer assigned a formally named track.

Tekion publicly presents Automotive Retail Cloud as part of its automotive retail platform. Its Digital Service Experience material connects scheduling, check-in, inspections, approvals and billing, and emphasizes reducing manual steps. These public descriptions support the choice to place battery capture inside a service visit and reuse vehicle context across staff roles. They do not establish compatibility with a private ARC data model. [Tekion platform](https://www.tekion.com/) · [Digital Service Experience](https://www.tekion.com/products/arc/dse).

The translation into product behavior is deliberate: reuse the same vehicle record, retain evidence sources, require confirmation before a reading affects decisions, restrict manager actions, and preserve a record of important changes. The project takes these as original design principles rather than reproducing private Tekion components.

**What was used:** Public workflow context; the owner's supplied palette and product brief; original code and screens; public government APIs; reviewed manufacturer warranty documents; and synthetic dealership records.

**What was not used:** Tekion credentials, approved APC endpoints, proprietary schemas, customer production records, an official wordmark, certification badges or endorsement. The local DMS boundary is simulated. An approved future integration needs separate documentation and commercial/technical authorization.

The public site and company page were accessible during PRD preparation. The specific NADA 2026 blog URL in the original brief was not retrievable through the browsing tool, so this document does not rely on that article for additional factual claims. [Company context](https://www.tekion.com/about-us).

<!-- pagebreak -->
# 06 Product strategy and differentiation hypothesis

The strategy is to build a battery history that the service lane writes and the appraisal desk reads. The differentiated experience is the handoff: service evidence, pack-aware history, a governed appraisal decision and a buyer report in one continuous workflow.

This is a differentiation hypothesis, not a claim that longitudinal battery products do not exist. The project did not perform an exhaustive competitor benchmark or prove category novelty. It also does not claim that a new interface creates a defensible battery measurement technology.

Three narrower alternatives were considered in the brief's scope decisions. A snapshot-only report would make the immediate reading easy to share but would not explain pack changes or earlier conflicts. A generic vehicle pricing engine would require valuation feeds and market calibration beyond the available evidence. A chatbot-first experience could answer questions but would not replace persistent observations, deterministic calculations or explicit approvals. The implementation prioritizes the evidence workflow that all of these would need underneath.

**Product principles:** Preserve observations before interpretation. Separate observation, estimate and conditional scenario. Prefer an honest unknown to a precise-looking guess. Keep the normal task short while making methodology inspectable. Let users see when new evidence makes an old decision stale without altering that decision. Publish only a purpose-built buyer snapshot.

The first usable unit is one vehicle with one service visit, one confirmed reading, one current assessment and one report. More vehicles demonstrate operational navigation, but inventory size is not the core innovation. Similarly, a live identity lookup provides context; it cannot prove the condition of the battery in that VIN.

**Hypothesis to test in a dealer pilot:** Compared with the dealer's existing appraisal process, retaining sourced service evidence may reduce repeated entry, improve explanation quality and help staff identify when another test is warranted. Commercial benefits remain unmeasured. Any future claim about higher offers, faster sales or reduced write-downs requires a designed study and actual outcomes.

The near-term strategy is a credible demonstration and disciplined acceptance. Production integration and broader measurement validation are separate investments, not implied by finishing the local build.

<!-- pagebreak -->
# 07 Users, permissions and jobs to be done

The primary user is a used-car manager or appraiser standing at a desk or beside an EV. Their job is to decide whether the battery evidence is usable, understand uncertainty and save an explainable offer. The product should answer “What do we know?”, “What is missing?” and “What action should I take?” before exposing detailed calculations.

| User | Main job | Implemented access |
| --- | --- | --- |
| Technician | Capture and confirm an observation during a visit | Vehicle evidence, capture, uploads and extraction; no appraisal acceptance |
| Manager | Review evidence and approve a decision | Capture, evidence correction/exclusion, policy and valuation edits, warranty inputs, decisions, publication and revocation |
| Sales staff | Explain permitted evidence to a buyer | Sanitized staff summaries and non-draft reports; no private attachments or offer details |
| Buyer/public visitor | Read a specific dealer-issued report | Only an active public snapshot addressed by its opaque token |
| Service advisor | Identify incomplete evidence and next action | Conceptual persona; no dedicated advisor login is implemented |

The local application offers seeded manager, technician and sales sessions. The server validates each role and its dealer scope. Choosing a role is intentionally easy for a hackathon demonstration; it is not employee identity verification. “Appraiser” maps to the implemented manager permission set rather than a fourth authentication role.

**Technician story:** As a technician, I can select an existing visit, enter a health reading with its date and distance unit, inspect the source and confirm it once, so that the appraiser receives the same evidence without transcription.

**Manager story:** As a manager, I can see the current pack's evidence, resolve a battery-inclusive starting price and accept or override the policy recommendation, so that the saved decision includes the assumptions I used.

**Buyer story:** As a buyer, I can distinguish the last recorded value from the estimate and see limitations, so that a dealer report does not look like a manufacturer guarantee.

Named employee identities, workforce provisioning, multi-factor authentication and configurable approval hierarchies are outside the current demo session model. These need a separate production identity design.

<!-- pagebreak -->
# 08 End-to-end journey and handoff

The demonstrated journey begins in the EV work queue. A staff member finds a vehicle by stock number, VIN, make or model, or uses an evidence-oriented queue filter. The vehicle record supplies identity, mileage, active pack and service context; capture does not create a second copy of the vehicle.

**1. Capture:** A technician or manager opens the service visit. Manual entry is the initial view. Upload photo exposes the attachment and configured OCR flow. Required measurement fields remain editable. Uploaded or extracted content is a proposal, not evidence in the assessment.

**2. Confirm:** The user explicitly confirms the reading. The backend checks measurement type, values, dates, pack, units, history consistency, attachment association and duplicates. A successful transaction stores the observation and source, updates the visit and vehicle revision, saves an assessment and appends an audit event.

**3. Review:** The updated vehicle workspace distinguishes the last observation from the estimated health interval. It shows evidence quality, current-pack history, excluded evidence, relevant events, warranty status and the next action. A manager can inspect assumptions or request more evidence operationally; an external test booking is not implemented.

**4. Decide:** The manager resolves the starting appraisal and whether it already includes battery condition. The backend applies the selected illustrative policy. Acceptance saves an immutable snapshot; a limited-evidence decision or override needs a reason. A later reading marks the earlier decision as having newer evidence.

**5. Publish:** The manager creates a report draft, previews the buyer-safe payload and explicitly publishes a version. Its unguessable token opens that exact snapshot. The public page and PDF use the same values. Revocation or expiry blocks active serving, while already downloaded files remain outside server control.

**Continuity acceptance:** The health value must be entered once, traceable from visit to assessment to report, and survive browser/backend restarts. The publication step creates a new version rather than rewriting the record a buyer previously received.

A saved appraisal is part of the demo sequence, but the report endpoint does not require an accepted appraisal. Evidence disclosure is intentionally independent of exposing an internal offer.

<!-- pagebreak -->
# 09 Scope and delivery status

The build is a working local application with a complete demonstration path. “Implemented” below means source and behavior exist; verification breadth is described separately. It does not mean every requirement of an enterprise rollout is satisfied.

| Capability | Status | Boundary |
| --- | --- | --- |
| Queue, vehicle workspace and responsive navigation | Implemented | Optimized for the seeded inventory |
| Persistent manual capture and confirmation | Implemented and exercised | Current pack; existing service visit |
| Image upload and local OCR | Implemented and exercised on macOS | Image files; no uploaded PDF interpretation |
| Assessment, evidence rubric and trend gates | Implemented and domain-tested | Illustrative allowances, not calibrated accuracy |
| Warranty headroom | Implemented for exact reviewed combinations | Other years and provisional rules remain unknown |
| Policy, base valuation, acceptance and override | Implemented and exercised | Dealer demo coefficients; no live pricing feed |
| Public reports, QR, PDF, expiry and revocation | Implemented and exercised | Dealer-issued summary; no certification |
| Public-data adapters and caching | Implemented; live probes recorded | Identity/recall/range context, not health inputs |
| Voice, assistant and independent-test tasks | Deferred | No simulated claim of an active provider |
| Approved Tekion integration and production identity | Future scope | No credentials or access fabricated |

Excluded work includes lease forecasting, connected-car accounts, hardware diagnostic integration, auctions/general valuation, F&I sales, cross-dealer sharing, marketplaces, battery-passport compliance and autonomous retail/wholesale/recycling decisions. These exclusions keep the product focused on service-to-appraisal continuity.

Several original requirements are implemented in a simpler form: scoped CSS instead of Tailwind, explicit SQL migrations instead of Alembic, JSON aggregates instead of a fully normalized domain schema, synchronous extraction instead of a job queue, and inline disclosure panels instead of a contextual assistant. These are deliberate local-build choices.

Other requirements remain partial: the frontend does not page through a large inventory, audit events do not have universal before/after snapshots, and dealership settings are not fully configurable. The gap register later in this PRD makes these limits explicit rather than treating a completion percentage as proof of full brief coverage.

<!-- pagebreak -->
# 10 Success measures and validation plan

The primary success criterion for the hackathon build is a reliable, explainable end-to-end demonstration. A user should follow one observation from a service visit through the current assessment into an approved appraisal and a published buyer report. The demonstration must also show a negative case so that its safeguards are observable.

| Measure | Definition | Current evidence |
| --- | --- | --- |
| Workflow completion | Confirmed reading reaches a published report without re-entry | Automated browser journeys and manual screenshot review |
| Persistence | Reading and decisions remain after refresh/restart | Persistent SQL storage and API/browser checks |
| Evidence integrity | Drafts/SOC/duplicates do not create unjustified health evidence | Domain/API and OCR negative tests |
| Decision traceability | Accepted amount retains policy, assessment and inputs | Immutable decision records and tests |
| Public privacy | Public payload omits staff-only fields | Explicit schema and API tests |
| Mobile usability | Navigation, capture and approval remain reachable | 390 px Chromium/WebKit emulation; physical-device check pending |
| Business benefit | Less re-entry, clearer explanations, better handoff | Hypothesis; no measured dealer pilot |

For a future pilot, record task completion rate, time from visit opening to valid confirmation, correction frequency, abandoned drafts, the share of appraisals blocked by missing evidence, and staff ability to explain the interval. Measure these with consent and minimize sensitive telemetry. A short usability study should include technicians, appraisers and sales staff rather than only developers.

Do not optimize for a larger average health estimate or a larger average offer. These are not success metrics for an evidence tool. Similarly, a low override rate could indicate either good policy fit or excessive friction; reasons and user feedback matter.

Potential performance targets include immediate-feeling local filtering and saved-evidence views that do not wait on public APIs. No percentile latency service-level objective has been established. Recorded test-run durations describe execution conditions, not customer task speed or production throughput.

Pilot acceptance should require no duplicate records after retry, no unauthorized decision mutation, a usable unknown-warranty state, no changed historical publication and successful assisted-technology operation. Market calibration, warranty applicability and employee adoption need evidence beyond the software tests.

<!-- pagebreak -->
# 11 Information architecture and operational states

Navigation is deliberately small: Work queue, Vehicles, Reports, and Sources & settings. Service capture is opened from a vehicle/visit rather than a generic capture dashboard. The public report is a separate, light buyer-facing surface without staff navigation.

| Route | Purpose | Principal user |
| --- | --- | --- |
| `/work-queue` | EV battery appraisals needing attention | All permitted staff |
| `/vehicles` | Inventory view with the same useful filters | All permitted staff |
| `/vehicles/:id` | Summary, Timeline, Warranty, Sources, Activity and appraisal | Role-dependent |
| `/service/:id/capture` | Manual/photo reading attached to an existing visit | Technician or manager |
| `/reports` | Saved report versions and publication status | Staff; drafts restricted |
| `/reports/:id/preview` | Preview and manager publication/revocation | Role-dependent |
| `/r/:token` | Read-only public report or unavailable status | Token holder |
| `/settings/sources` | Source provenance and manager policy configuration | Role-dependent |

The vehicle detail uses tabs for evidence areas and an appraisal column on desktop. On small screens the content stacks and a Review appraisal shortcut follows the health summary. Navigation marks nested vehicle/report routes as active. Phone navigation is fixed at the bottom with visible labels; capture confirmation is offset above it.

Operational states are part of the product. Loading uses matching placeholder cards. An unavailable record or failed request shows a meaningful message and retry where supported. Empty search results offer filter clearing. Capture distinguishes uploading, extraction, saving and completed confirmation. Invalid evidence remains a visible error rather than a disappearing toast.

Session expiry returns the user to demo sign-in, then restores a locally preserved capture draft. Report links resolve to active, expired, revoked or not-found responses. A stale decision request cannot silently approve against newer evidence or policy.

**Known limits:** Sources and settings share one route rather than separate policy/source destinations. The queue API has pagination but the UI fetches the default page. The zero-inventory view shares the “No matching vehicles” treatment rather than a dedicated onboarding state. These are acceptable demonstration limits but need attention before larger dealer use.

<!-- pagebreak -->
# 12 Desktop work queue design

![Desktop work queue after the reference-led refresh. Synthetic inventory; screenshot is an implementation artifact, not a dealership production record.](queue-desktop.png)
<!-- image-layout: crop:0,0,1440,960 -->

The desktop screen prioritizes vehicle identity, battery evidence and next action. Its white navigation shell, emerald active item and pale neutral canvas follow the owner's desktop reference. The small service-to-report strip explains the workflow without becoming a marketing hero. The inventory count and segmented counts come from fetched records.

Each row includes make/model/year and stock, mileage, the health interval or insufficient-evidence text, evidence quality, the most recent reading and an explicit action. The same row structure supports stable, stale, cold-start and conflicting histories. The app does not replace unknown warranty applicability with a generic promise.

**Design acceptance:** Text remains readable at normal desktop width; the action is identifiable without hover; supporting detail does not compete with vehicle identity. Search and filters remain visible above the table. Teal indicates interaction and selected state, while amber calls attention to review conditions. A cold start is operationally actionable without implying battery damage.

The screenshot is cropped to the first desktop viewport for readable review. The complete captured page remains in `docs/queue-desktop.png`. Queue behavior is implemented in `Queue` within `apps/web/src/main.tsx` and responsive styles in `style.css`.

<!-- pagebreak -->
# 13 Work queue requirements and filtering

**Q-01 — Search:** Users can search stock number, VIN, make and model. The frontend combines these fields case-insensitively. Search text is stored in the URL so a view can be revisited. This is local filtering of the fetched inventory, not a server-wide search across an arbitrary dealership database.

**Q-02 — Action segments:** Needs action, Ready for appraisal and All vehicles display actual counts from the loaded records. The current classification uses the assessment quality: limited evidence is “needs action”; other quality levels are “ready”. This is a useful shorthand, but it is not a complete operational task-state engine. Policy or warranty gaps may still require review on a vehicle in the ready segment.

**Q-03 — Focused filters:** Make and demo scenario filters reduce the list. The scenario selector is explicitly demo-oriented. There is no inactive date-range, language or dealer-group selector. The separate Vehicles route initially selects the all-vehicles view.

**Q-04 — Row behavior:** The vehicle-name link opens detail. A separate action opens capture for a cold start or evidence/appraisal review when readings exist. The whole row is not a competing nested link. On mobile, the information becomes an individual rounded card with a full-width action and labels for estimated health and evidence quality.

**Q-05 — Evidence recency:** The queue displays the latest confirmed eligible reading date and age when available. The date is distinct from the assessment date. “No reading yet” and “Start the Timeline” guide a cold-start user instead of showing a fabricated baseline health value.

**Q-06 — Recoverability:** Loading and server failure must not masquerade as zero vehicles. A retry can request data again. Empty filter results can clear filters. The current empty inventory experience needs a more specific message before production onboarding.

**Scaling limit:** The API validates offset and limit, with a maximum of 100 and default of 50. The UI's counts are complete for the 26 seeded vehicles but would need server-side filtering/counts or page traversal for larger inventory. This limit is a documented follow-up, not hidden behind a claim of unlimited scale.

<!-- pagebreak -->
# 14 Vehicle workspace and health summary

![Vehicle summary and appraisal workspace. This cold-start vehicle has received a confirmed test reading; displayed numbers come from the disposable browser journey.](detail-desktop.png)
<!-- image-layout: crop:232,130,1440,790 -->

The vehicle header shows year/make/model, stock context, labeled mileage and masked VIN with a copy control. Add reading opens the associated service capture. Role permissions govern whether appraisal controls appear.

The teal health card separates three concepts: the estimated interval, the last recorded observation and evidence quality. It also states the next action. Why this estimate expands the selected measurement method, excluded-input count, assumptions and available conditional scenarios. Warnings remain visible below the summary rather than disappearing after a toast.

On desktop the evidence column is wider and the appraisal column stays in context through sticky positioning. On mobile the summary comes first and a direct Review appraisal link reaches the decision. There are no independently scrolling evidence panes.

**Acceptance:** Changing a confirmed eligible reading must change the backend assessment when the rule warrants it; the frontend must not calculate an alternative answer. Saved decisions must remain unchanged. A limited interval can coexist with an “Obtain more evidence” action. Strong evidence is a rubric result, not a badge of independent verification.

The screenshot's values represent one test state. They are not hardcoded health or pricing promises in the interface.

<!-- pagebreak -->
# 15 Timeline and evidence presentation

**T-01 — Honest axes:** The chart uses actual elapsed dates on the horizontal axis and a 0–100% vertical scale. It does not space observations evenly by index or crop the axis to dramatize a small change. Time spacing communicates whether observations span weeks or years.

**T-02 — Observations:** Confirmed points are rendered separately from textual estimates. Source markers distinguish independent tests from diagnostic/transcription points. The chart legend and evidence records provide another way to inspect the information. The current build does not draw a future projection line; eligible conditional scenarios are described in the estimate explanation.

**T-03 — Pack boundaries:** Original and replacement packs are separate chart series. The chart must not draw a degradation line through an installation event as if the same pack improved suddenly. The current assessment uses the active pack and compatible measurement group. Old-pack history remains inspectable in the staff workspace.

**T-04 — Evidence list:** Chronological records show measured percentage, date, distance, source, provenance, actor and state where permitted. Staff can inspect a controlled original attachment. The list provides a textual alternative to reading chart positions. Sales summaries remove private details and attachment access on the server.

**T-05 — Conflicts and exclusions:** A confirmed but conflicting value is not automatically erased. It contributes to a review condition under the engine's deterministic rules. A manager can explicitly exclude a record with a reason or correct it through supersession. Excluded/superseded records remain visible and do not masquerade as active evidence.

**T-06 — Service context:** Service events can annotate the chart and history. A documented replacement explains a new pack segment. A software event is contextual only: proximity does not prove that an unexpected jump is valid. No inference of abuse, fast charging or fraud is made from a repair order or a high BMS reading.

**Current UI limits:** The chart tooltip is a compact date/value aid; the evidence list carries richer source and pack information. There is no dedicated service-event creation screen or pack-installation authoring workflow. Seeded/imported records support the demonstration; extending those authoring paths is future work.

<!-- pagebreak -->
# 16 Mobile service capture design

![Actual WebKit touch-emulation viewport at 390 × 844. The manual-first selector and confirmation bar remain above labeled bottom navigation.](capture-viewport-webkit.png)
<!-- image-layout: fit:220,475 -->

Capture opens with vehicle and repair-order context. Enter reading is the default method; Upload photo exposes the existing image/OCR flow. An attached image remains visible for review even after switching the selector. This avoids detaching the source from the confirmation decision.

The form uses large controls and 16 px mobile input text. Reading and odometer fields request numeric input where supported. Optional temperature, state of charge and notes do not require invented information. The sticky confirmation bar states that only confirmed health readings affect the assessment.

**C-01 acceptance:** A mobile user can enter the measurement, date, odometer/unit, source and method, confirm it once, and open the updated appraisal. A save failure preserves the form. Physical-phone keyboard and camera behavior still need device acceptance; the screenshot and tests are browser emulation, not a phone test.

The bottom bar intentionally remains available for navigation. Safe-area padding and confirmation offset prevent overlap with its touch targets. The form itself scrolls as one page.

<!-- pagebreak -->
# 17 Capture validation and review rules

Capture validation is authoritative on the backend. Browser inputs improve usability but do not define the evidence rules. A draft can be stored without becoming eligible health evidence; confirmation performs the decisive checks.

| Input or condition | Implemented behavior | Product reason |
| --- | --- | --- |
| Percentage outside 0–100 or non-finite | Reject invalid request/value | Do not normalize impossible evidence into credibility |
| Charge or ambiguous measurement | Confirmation rejected | State of charge is not usable-capacity health |
| Missing/unknown method or capacity reference | Confirmation blocked | Comparable basis is necessary |
| Date after assessment clock or before Jan 1, 2000 | Reject | Prevent impossible/future readings |
| Reading before documented pack start | Reject draft | Preserve segment chronology |
| Unsupported unit | Reject; mi and km accepted | Conversion must be explicit |
| Odometer contradicts earlier/later history | Reject for review | Do not silently repair source data |
| Same date, pack and value; or same attachment | Duplicate conflict | One observation should not count twice |
| Extracted VIN differs from vehicle | Draft association blocked | Prevent attaching another vehicle's test |
| Active pack changes after draft | Confirmation conflict | Require review against current context |

Kilometers convert by 0.621371192237334 miles per kilometer. The record preserves the entered odometer/unit and raw percentage alongside normalized miles. Percentages are not rounded away in the source record; whole-number intervals are a presentation choice in the assessment.

Exact duplicate detection is deliberately conservative. A separately saved test on the same date with the same value and pack is also rejected, even if its source differs. Different values on the same day can be retained, but the engine groups them as one independent date and may flag disagreement. Perceptually identical photos with different bytes are not guaranteed to share an attachment hash.

A conflict in the health series is generally a review warning rather than a capture rejection. This preserves surprising observations while preventing automatic strong-evidence treatment. Managers resolve exceptions through explicit review/correction rather than the application inventing an explanation.

**Acceptance evidence:** API tests cover unit preservation, duplicate photo/test confirmation, odometer consistency, pack dates, stale-pack drafts, model association and SOC rejection. Browser tests also exercise the ambiguous-charge negative path.

<!-- pagebreak -->
# 18 Image upload, OCR and provider boundaries

Photo capture is real when a supported local provider is configured. The implemented default on the tested macOS machine is an included Swift adapter using Apple Vision. Tesseract is an optional configured executable. There is no paid model dependency, canned “92% extracted” response, remote vision account or hidden LLM calculation.

The upload endpoint accepts readable PNG, JPEG or WebP, up to 8 MB and at most 20 million pixels. Pillow verifies the actual image, converts it to RGB and stores a generated JPEG under a SHA-256-based filename. Original filenames are not used as paths. Re-encoding removes unnecessary embedded metadata; attachment retrieval requires a permitted staff session and dealer-scoped record.

Extraction is explicitly requested and runs with a bounded 25-second subprocess timeout. Fixed argument arrays avoid shell evaluation of document content. The parser reads up to 10,000 characters of recognized text and looks for explicit health labels such as state of health, battery health or SOH. It also looks for odometer/unit, an ISO-format date and a labeled VIN. Multiple health values, low OCR confidence and unrecognized health remain review conditions.

A charge-only image does not become a health observation. The synthetic charge fixture is intentionally ambiguous; the health fixture has an explicit label. These fixtures are marked as samples, not forged OEM certificates. Extracted fields can be edited before confirmation, and the original image/transcript remains available for comparison.

**Unavailable provider:** The image is still stored. The UI asks for manual review instead of claiming extraction succeeded. Unreadable images and process failure return an actionable message. Tesseract exists as an adapter option but was not executed in the recorded checks.

**Limits:** There is no uploaded-PDF diagnostic extraction, broad OEM layout catalog, model-specific measurement calibration or speech recognition. OCR output is a candidate, not proof that the diagnostic method is valid. The image and its text cannot invoke publication, change an offer or execute instructions in the application.

Implementation: `adapters/extraction.py`, `adapters/files.py`, upload/extract API routes and `scripts/native/vision.swift`.

<!-- pagebreak -->
# 19 Evidence lifecycle, amendments and provenance

Evidence has a lifecycle rather than a mutable percentage field. Local form values are preserved while a technician works. A server capture draft remains separate from confirmed readings. Confirmation creates an observation/source record in one transaction and increments the vehicle revision.

| State or operation | Effect on assessment | Preservation rule |
| --- | --- | --- |
| Local form draft | None | Browser local storage supports recovery |
| Server capture draft | None | Review and confirmation required |
| Confirmed reading | Eligible only if pack/method/basis rules pass | Raw and normalized fields retained |
| Manager exclusion | Removed from eligible evidence | Original record and reason retained |
| Supersession/correction | Replacement may become eligible | Original becomes superseded; amendment snapshot retained |
| New reading after decision/report | Current view recalculates | Existing decision/report is not rewritten |

A correction requires a manager, expected vehicle revision, reason and operation identifier. It cannot move a reading between packs. It preserves an original snapshot, records the replacement and appends an amendment/audit event. The current capture path is designed around the active pack; editing an older pack is not a general historical-import UI.

Provenance categories distinguish synthetic fixtures, dealer-entered observations, curated source documents, live external results and cached external results. “Confirmed” means a user confirmed an application observation. It does not convert dealer evidence into independent manufacturer verification. A live network request also does not make its vehicle identity result infallible.

Retry behavior is part of the lifecycle. A confirmed draft returns its existing reading on retry. The browser stores the draft ID and request fingerprint so a lost response can be retried without creating a second observation. Conflicting reuse of operation identifiers is rejected where those keys govern decisions, corrections or reports.

The current audit stream records role, entity, action and UTC time. Decision snapshots and reading amendments carry richer context. A universal immutable before/after event ledger with named employee identity and correlation IDs is not implemented. Before production, draft retention, local-storage cleanup on shared terminals and audit export policies need explicit decisions.

Acceptance requires that later correction improve the current view while a previously published version remains reproducible from its own saved payload.

<!-- pagebreak -->
# 20 Battery terminology and measurement model

**Battery health** means remaining usable capacity relative to the relevant original or documented reference capacity, according to the measurement method. It is not an absolute guarantee of real-world range or a measurement of every possible battery defect.

**State of charge** describes how full the battery is at the time of observation. A battery can be at 80% charge while its usable capacity is near its original capacity, or at 100% charge with reduced usable capacity. Charge limits, “fully charged” messages and dashboard distance remaining are therefore not health inputs.

**Observation** is the confirmed source value with date, odometer, source and pack. **Estimate** is the backend interval generated by versioned assumptions. **Scenario** is a conditional continuation of an observed trend when evidence gates permit it. These three must remain separately labeled in normal use and in reports.

**Measurement method** currently distinguishes BMS capacity estimate, measured usable energy and unknown. **Reference basis** distinguishes original usable capacity, documented replacement reference and unknown. Unknown method/reference cannot be confirmed into the primary assessment through the capture flow.

A method category is a useful partition, not proof that every OEM diagnostic tool inside it is interchangeable. Battery temperature, state of charge at measurement and procedure can affect interpretation. Optional fields preserve supplied context; the software does not infer missing temperature, charging history or lifetime climate from the dealer's address.

**Pack segment** separates observations belonging to the original physical pack from a documented replacement. A replacement reference may differ from the original vehicle reference. The original vehicle age, current pack age and warranty age must not be collapsed into one number.

**Evidence quality** is a transparent product rubric based on independent dates, span, recency, source allowance and warnings. It is not a calibrated 95% confidence statement. “Strong” does not mean independently tested, and “limited” does not mean defective.

**Warranty capacity provision** is an applicable manufacturer's contractual condition under specific terms. It is not a universal threshold for end of useful life. EPA-rated range is an original vehicle rating; it is not the observed capacity health of the current pack.

<!-- pagebreak -->
# 21 Assessment eligibility and comparability

The assessment engine is plain Python in `apps/api/app/domain.py`, independent of FastAPI and the UI. Its current method version is `interval-v1`. No language model calculates the health interval, trend, warranty headroom or appraisal adjustment.

The eligibility pipeline first selects confirmed health readings for the requested active pack with a usable-capacity basis. It excludes invalid physical percentages, boolean values masquerading as numbers, non-finite values and malformed/future dates. It removes unknown measurement methods and reference categories from primary calculation. The eligible set is sorted deterministically by measurement date, creation timestamp and identifier.

The latest eligible method/reference pair selects the primary comparison group. Other compatible-pack observations remain in history but do not enter that group's estimate. This protects against combining a measured usable-energy test with a BMS estimate or mixing original and replacement reference categories. It also means that changing the latest method can change the assessment's input set; reviewers need to inspect the disclosed basis.

Legacy records without explicit method/reference metadata use BMS/original-capacity defaults for backward compatibility. They retain their demo/dealer provenance. This is a pragmatic seed/migration allowance and should not be generalized into automatic equivalence across arbitrary legacy dealer data.

Observations on the same date are grouped. The daily value is the median and the daily source allowance is the most conservative allowance among that day's observations. Each date contributes at most one independent evidence count. More images or repeated tests on one day therefore do not automatically create a longer history or strong evidence.

The response retains input reading IDs, pack, selected method/reference, latest raw observation, exclusions, reason, quality, warnings and assessment date. Explicit exclusions include invalid percentage/date and incompatible-method cases. Not every absent eligibility condition is separately enumerated in the returned exclusion list; fuller diagnostic explanations are a potential improvement.

**Acceptance:** Drafts and non-health measurements cannot influence the primary estimate; old packs cannot influence current-pack calculations; a source's original precision remains available; one day of evidence cannot create a longitudinal trend. Current responses recalculate for the assessment clock, while decisions and reports retain the saved assessment values they used.

<!-- pagebreak -->
# 22 Deterministic interval calculation

The interval is a transparent allowance calculation, not a trained predictive distribution. Its center is the most recent eligible day's median. Historical readings support conflict detection and the evidence rubric; they are not all averaged into the current center.

| Source type | Illustrative base allowance |
| --- | --- |
| Independent test | ±1.5 percentage points |
| OEM diagnostic tool | ±2 percentage points |
| OEM dashboard | ±3 percentage points |
| Manual transcription or unrecognized source fallback | ±4 percentage points |

**Formula:** allowance = latest-day source allowance + minimum of 8 and `(age in days / 365 × 2)` + 4 when there is any warning. The last term also applies to a stale-evidence warning, not only a conflict. The lower bound is floored and clamped at zero; the upper bound is ceiled and clamped at 100. This produces sensible whole-number ranges without changing raw observations.

**Worked example, checked against the code:** One OEM diagnostic health reading of 91%, dated Nov 16, 2026, assessed that day, yields a 2-point allowance and an 89–93% interval. Evidence quality is limited because there is only one independent date. The observation stays 91%; the application does not relabel the midpoint as a new measurement.

A same-day set can have a median different from the last recorded raw value. For example, two eligible values of 91% and 93% have a daily center of 92%. If the day's most conservative source allowance is 4 points and there are no warnings, the interval is 88–96%. The UI must still identify the last observation separately.

**Sensitivity:** Freshness widens the range as evidence ages. An unexplained increase above 4 points, an adjacent absolute difference above 10 points, or same-day spread above 5 points adds review warnings. A nearby service event does not remove those warnings.

These allowances have not been calibrated against an OEM-labeled validation set. Their value is reproducibility and visible assumptions. They should be replaced or versioned if future empirical evidence supports a different uncertainty treatment.

<!-- pagebreak -->
# 23 Evidence quality, trend and conditional scenarios

The evidence rubric is deterministic and explainable. It uses independent dates, elapsed span, latest-reading age, source allowances and warnings. It does not assign a statistical confidence percentage.

| Quality | Rule in the current engine | Intended action |
| --- | --- | --- |
| Limited | Fewer than two independent dates, or any warning | Obtain more evidence; manager review reason if proceeding |
| Strong | At least four dates spanning 365 days, latest within 180 days, each daily allowance at most 2 points, no warnings | Open appraisal with the available evidence |
| Moderate | At least two dates, no warnings, and not meeting all strong criteria | Open appraisal; inspect limitations |

Evidence older than 365 days is stale and receives a warning. A repeated same-day reading does not increase the independent-date count. A high BMS observation does not prove fraud; unexplained behavior is a reason to inspect the source.

Trend fitting requires at least three comparable dates spanning 183 days in the same current pack group and no warnings. The engine calculates slopes for pairs at least 60 days apart and takes the median pairwise slope. It uses years of 365.25 days and reports percentage points per year, rounded to two decimals. This is more resistant to a single pair than relying only on two endpoints, but it is not a guarantee against outlier influence.

When the gate passes, 12- and 24-month scenarios continue the observed slope from the current interval and add one uncertainty point per projected year. Bounds are rounded and clamped. These are conditional scenarios, not a promised future capacity or an exact remaining-life estimate. A positive observed slope is not transformed into an accusation or silently forced to degradation.

The UI displays eligible scenario values inside Why this estimate. It does not draw a future line in the current chart. A single reading, insufficient time span, conflict or stale warning suppresses trend/scenarios.

**Acceptance:** No trend from one reading; no trend crossing a pack replacement; no automatic conflict clearance from software context; no NaN, infinity or reversed display interval. Warranty expiry and 70% capacity are never used as universal battery end-of-life dates.

<!-- pagebreak -->
# 24 Pack segments and service context

A battery replacement is a change in the physical object being assessed. Vehicle identity stays the same, but a battery trend must stop at the old pack and begin with evidence for the replacement. The application stores pack-segment metadata and a current-pack identifier on the vehicle.

A segment can include its identifier, start date and odometer, predecessor, replacement evidence and verification state. The seeded examples use “original” and “replacement” labels with explicit demo provenance. A synthetic installation event supplies replacement context. The app does not claim to read serial numbers from vehicle hardware or verify a real installation.

**P-01 — Association:** Capture is attached to the current pack. A reading before its documented start is rejected. If the pack changes after drafting, confirmation stops with a conflict so the user can review the source again.

**P-02 — Calculation:** Primary health and trend calculations use only the current segment and compatible measurement group. Old readings remain available to staff, but are not joined to the new pack or used to raise its independent evidence count.

**P-03 — Report:** The public report uses the current pack's selected readings and includes limited start/verification context. It explains that earlier-pack readings are excluded from the current estimate. It does not expose internal installation notes or raw service attachments.

**P-04 — Warranty:** Replacement does not automatically reset the original warranty. None of the active registry rules implements a recall-program reset. A future reset requires a specific OEM program, applicable vehicle and documented installation record, plus a versioned application rule.

Service-event rendering accepts contextual records and the demo includes pack replacement. Tests verify that a software update does not excuse a conflicting health change. There is no complete event-entry screen for software updates, faults, recall work or replacement installation. Those are future integration/authoring needs.

The distinction among original vehicle age, pack age and warranty age is a requirement for future expansion as well. A replacement may improve measured capacity while leaving original vehicle coverage dates unchanged. Keeping those concepts separate is essential to explain the appraisal honestly.

<!-- pagebreak -->
# 25 Warranty registry and supported combinations

Warranty is decision context, calculated separately from battery health and pricing. The registry is versioned code in `warranty.py`, with manufacturer/model/year, market, duration, mileage basis, capacity provision, start basis, transfer notes, source URL, locator, review date and status.

| Exact combination | Registry status | Terms encoded for this build |
| --- | --- | --- |
| US 2023 Ford Mustang Mach-E | Verified rule; vehicle eligibility still required | 8 years/100,000 miles, 70% capacity provision; original start basis; California exception needs review |
| US 2023 Chevrolet Bolt EV | Verified rule; vehicle eligibility still required | Original 8 years/100,000 miles; 60% capacity provision; no automatic replacement reset |
| US 2023 Chevrolet Bolt EUV | Verified rule; vehicle eligibility still required | Same reviewed original-term structure, separately versioned model rule |
| US 2023 Hyundai Ioniq 5 | Provisional and inactive | Headroom/threshold not applied pending capacity and transfer clarification |
| Other model years/models | Unsupported | Needs warranty verification |

The Ford and Chevrolet thresholds describe the reviewed documents' capacity provisions and dealer/manufacturer determination, not approval of a claim based on this app's interval. Their underlying booklets and limitations are linked in the application. [Ford booklet](https://www.fordservicecontent.com/Ford_Content/Catalog/owner_information/23MYUS_Ford_MachE_WTY_V5.pdf) · [Chevrolet booklet](https://contentdelivery.ext.gm.com/bypass/gma-content-api/resources/sites/GMA/content/staging/MANUALS/5000/MA5698/en_US/5.0/23_CHEV_WM_en_US_U_16451727B_2022AUG29_Rvsd1.pdf).

The Hyundai handbook was reviewed, but the implementation conservatively leaves the rule inactive because the capacity/usage-loss wording and transfer applicability require clarification. The PRD records that implementation decision rather than resolving the manufacturer wording itself. [Hyundai handbook](https://sweb-owners.hyundaiusa.com/content/dam/hyundai/us/myhyundai/manuals/factory-warranty/2023/2023-Hyundai-Owners-Warranty-Information-Handbook.pdf).

“Verified rule” is not “verified VIN warranty.” Vehicle-level first-use evidence, market, sale jurisdiction, transfer eligibility and exclusions remain necessary. Registry support is not generalized from 2023 to 2024 because a vehicle looks similar. Curated documents are labeled as curated, not a live OEM entitlement service.

No universal 70% default, recall-applicability inference or pack-replacement warranty renewal is implemented. The warranty card remains unknown where support is missing.

<!-- pagebreak -->
# 26 Warranty application and headroom calculation

Managers can review a vehicle's actual in-service date, US market, sale-state code, ownership/transfer eligibility, start-date verification and supporting note. Saving those inputs requires the expected vehicle revision and a substantive evidence note. The backend validates dates and jurisdiction rather than substituting January 1 of the model year.

The coverage engine first checks that an exact verified rule exists. Unresolved market, jurisdiction or transfer applicability blocks both headroom values. Ford's California start-basis exception remains a review condition. A provisional rule returns its limitation instead of a calculated coverage promise.

After applicability passes, each remaining limit is calculated independently. Mileage remaining is the rule's absolute odometer limit minus current normalized miles, clamped at zero. Expiry adds the rule duration to the documented start date, with a February 28 fallback for leap-day arithmetic. Time remaining is expiry minus the assessment date, clamped at zero. Either exhausted limit marks coverage expired.

**Worked demonstration, checked against code:** For the seeded 2023 Mustang Mach-E with documented demo start Apr 18, 2023, Illinois applicability and 99,500 miles, assessment on Nov 16, 2026 produces an expiry of Apr 18, 2031, 1,614 days and 500 miles remaining. The vehicle is near its mileage limit, not its time limit. “Whichever comes first” stays visible; the app does not invent a combined lifetime number.

If the start date is missing but applicability and mileage are known, miles can remain visible while time stays unknown. Conversely, a valid start date can preserve time headroom when odometer is unavailable. Missing eligibility differs from missing one arithmetic input and must not be treated as the same case.

The initial brief asked for a case near both time and mileage expiry. The seeded near-limit example currently demonstrates mileage proximity only; boundary tests exercise expired time/mileage conditions. A dedicated near-both seed remains a useful demo improvement.

**Acceptance:** Actual dates, correct units, separate limits, explicit missing inputs, source link and no automatic replacement reset. Warranty terms add no dollar premium in the appraisal engine. Manufacturer claim approval and exclusions remain outside the application.

<!-- pagebreak -->
# 27 Starting value and battery adjustment policy

Battery Timeline does not estimate the complete market value of a vehicle. The starting appraisal is a dealer input or synthetic dealer value with source and effective date. The manager must resolve whether that base already incorporates battery health before applying a separate battery adjustment.

The initial `demo-v1` policy uses 90% reference health, $125 per percentage point, a symmetric $1,500 cap and zero reserve. These coefficients are explicitly illustrative dealer assumptions. They are not derived from auction data, validated willingness to pay or an aggregate resale-premium study.

For each health-interval endpoint, adjustment is `(health − reference health) × dollars per point`, bounded by the positive/negative cap and rounded to dollars. The suggested appraisal adds that adjustment to the base, subtracts any configured limited-evidence reserve and floors the result at zero. The interval remains visible.

**Checked example:** A fresh 91% OEM observation produces 89–93% health under the engine. With a $24,500 base, battery not already included and default policy, adjustments are −$125 to +$375, reserve $0, and suggested appraisal $24,375–$24,875. This is arithmetic under a demonstration policy, not a market forecast.

| Inclusion status | Behavior |
| --- | --- |
| Yes, battery already included | Additional battery adjustment and reserve both zero |
| No | Apply the selected policy to the assessment interval |
| Unknown | Block recommendation until the manager resolves it |

No usable health interval also blocks recommendation, even if a base value exists. Limited evidence with an interval recommends obtaining more evidence and requires a manager reason to proceed. Warranty is displayed as context and has no automatic price coefficient.

Managers can save new immutable policy versions with reference, coefficient, cap and reserve. Existing decisions retain their old policy snapshot. Current approval behavior is a fixed manager permission/reason rule; a configurable approval matrix and policy effective-date scheduling are not implemented.

The price breakdown exposes base, adjustment, reserve and suggestion. This makes double counting and uncertainty visible instead of hiding them inside a single “AI offer.”

<!-- pagebreak -->
# 28 Appraisal acceptance, overrides and audit

A recommendation remains a preview until a manager explicitly accepts or overrides it. The API receives the expected evidence revision, decision revision, policy version, saved base, battery-inclusion status and operation ID. It rejects stale or unsaved inputs so a second user cannot silently approve an earlier screen's assumptions.

**Accept:** With a valid interval, the default accepted amount is the rounded midpoint of the recommendation interval. The saved record also retains the full interval. A limited-evidence acceptance requires a reason of at least ten characters after trimming leading/trailing whitespace. The midpoint is a deliberate demo selection rule, not evidence that the center is the true market value.

**Override:** The manager supplies an explicit amount and reason. The record preserves the original recommendation, assessment and policy beside the accepted amount. The override does not rewrite an observed battery percentage or tune the assessment to justify the price.

A decision snapshot includes vehicle/evidence revision, assessment inputs and result, policy, base value and provenance/effective date, inclusion status, recommendation, accepted amount, reason, role and UTC timestamp. A short customer-facing note is grounded in available readings and warranty verification status; it does not promise a higher offer.

Operation identifiers support retry after a lost response. The same identifier with different request inputs is a conflict, not an update to a prior decision. Serialized writes and optimistic revisions protect competing acceptance requests. The vehicle's decision revision increments independently from evidence revision.

When new evidence or other vehicle-revision changes occur, the UI marks prior decisions as having newer evidence. That flag is a revision-difference signal; it can also arise from identity, valuation or warranty changes, not solely a new battery reading. A future refinement should label the actual change category more precisely.

**Audit limitation:** The system records the demo role as actor, not a named verified employee. Audit events have entity/action/time, while decisions retain detailed snapshots. Production staff identity, universal before/after event references and approval delegation are future requirements.

Acceptance tests cover immutability, preserved overrides, double-count prevention, reason requirements, stale revisions, policy changes and competing retries.

<!-- pagebreak -->
# 29 Buyer report experience

![Buyer-facing report from the browser workflow. The teal interval card distinguishes the estimate from the last recorded reading. No internal offer is included.](report-mobile.png)
<!-- image-layout: crop:0,0,390,1080 -->

The report is titled Battery Health Report with the subtitle Dealer-issued evidence summary. It includes minimal vehicle identity, masked VIN, version, assessment date, estimated interval, latest observation, evidence quality, current-pack readings, warranty information and limitations. The layout is light and readable on a phone.

The simplified chart is backed by a textual reading list. Pack context makes clear that old-pack observations do not describe the replacement's current health. Where warranty support is missing, the report says so. There is no unsupported range-today estimate or independent certification badge.

The QR and accessible text link open the exact version. A PDF download uses the same saved payload. Sales staff can show the report without receiving the manager's base appraisal, reserve or override explanation.

**Acceptance:** A buyer should distinguish recorded evidence from an estimate, see who issued the report and understand the main limitations. Active status, revocation and expiry are enforced by the server. Downloaded copies cannot be recalled. The screenshot is synthetic test output and is not an actual customer report.

<!-- pagebreak -->
# 30 Publication, privacy, QR and PDF

Creating a report saves an immutable, sanitized draft payload and a random URL-safe token generated from 32 random bytes. Version numbers increment per vehicle. An optional operation ID makes report creation retryable without generating accidental duplicate versions. Publication is a separate explicit manager action.

The snapshot is allowlisted: buyer vehicle identity, masked VIN, normalized mileage, health interval and latest value, quality/reason/warnings, selected current-pack observations, limited pack context, warranty summary/coverage, dealer, dates, version and limitations. It excludes customer contact data, technician personal details, internal notes, raw attachments, base prices, reserves and override reasons.

A SHA-256 integrity identifier identifies the saved payload. It is not a manufacturer signature, scientific proof or certification. Public responses have a dedicated Pydantic model rather than exposing a raw staff vehicle and relying on the frontend to hide fields.

Reports normally expire 90 days from the assessment clock date; the creation API permits a bounded validity period of 1–365 days. A revoked version cannot be republished. Expired or revoked public routes return an unavailable response and do not continue serving the PDF/QR as active. Later evidence leads to a new version, not a change to the old payload.

`PUBLIC_BASE_URL` constructs report links. A localhost QR is usable only on the host computer. A phone demonstration requires a reachable LAN or hosted URL and a newly published version with that base. Test-generated QR artifacts point to disposable test infrastructure and should not be treated as permanent demo links.

The PDF renderer is ReportLab, with vector chart marks and an embedded QR. It reads the same snapshot as the web view. Native PDFKit/Vision checks previously compared values, decoded the QR and rendered both pages of a sample. Pagination was corrected so the warranty heading stays with its explanation.

Public API responses use noindex/no-store headers and a database-backed per-client request counter. The public site is read-only. Copying a report link is local sharing functionality; no email, SMS or outbound partner message is sent.

<!-- pagebreak -->
# 31 Vehicle identity and recall context

Public identity and recall data help staff understand a vehicle, but neither is a battery-health measurement. These integrations are server-side adapters and are optional to viewing already saved evidence.

**VIN identity:** The vPIC adapter uses the documented DecodeVinValuesExtended endpoint with model year. It inspects returned Make, Model, ModelYear, ErrorCode and ErrorText rather than treating HTTP 200 as verification. A partial VIN, nonzero provider error or year mismatch requires review. The manager can resolve identity with visible manual/unverified provenance. [vPIC documentation](https://vpic.nhtsa.dot.gov/api/).

The recorded live probe used a public documentation example, not a seeded inventory VIN. Its provider error code was 6 and the result remained partial/review-required. The synthetic `DEMO...` inventory identities were never claimed as successfully verified by NHTSA. This distinction is essential when showing the integration in a jury demonstration.

**Recall context:** The recall adapter queries by model year, make and model and returns campaign number, component, summary and received date. The label says model-level recall information. The implementation maps Ford's dealer model spelling to the provider's “MUSTANG MACH E” spelling for the request without rewriting vehicle identity. [NHTSA datasets and APIs](https://www.nhtsa.gov/nhtsa-datasets-and-apis).

A returned campaign is possible applicability information. It does not establish that this VIN has an open recall, received a replacement or completed a repair. Completion requires supported vehicle-specific evidence. Recall counts and owner complaints are not used in the health engine or an individual failure-probability score.

**External context requirements:** Show provider/source and retrieval time; distinguish live from cached; retain a manual resolution route when identity is incomplete; do not block the saved Timeline during an outage; and never let a public lookup silently change a confirmed measurement.

The application provides Sources controls on the vehicle and a source registry in settings. The live smoke artifact records a successful model-level recall response with six results at that retrieval time. Counts are historical probe output and may change; they are not hardcoded product metrics.

<!-- pagebreak -->
# 32 EPA matching, cache behavior and source integrity

EPA/FuelEconomy.gov supplies original rated vehicle information, not the current capacity of a battery. The adapter follows model menus to candidate model families and then option records. AWD/RWD, battery and trim variants remain explicit choices. It does not take the first returned record as a match. [FuelEconomy.gov service documentation](https://www.fueleconomy.gov/feg/ws/).

Before saving a match, the selected full record must agree with its menu identity, year, make, exact provider model and ID. Incomplete variant retrieval blocks a confident selection. The recorded live probe found eight candidate options for the example family and checked a full record against the menu. That probe did not select an EPA record for a synthetic dealer vehicle.

**Source states:** Live means fetched successfully during the operation. Cached means a previously retrieved external payload is being shown after a failed fetch. Curated means a reviewed source/rule. Demo fixture means synthetic context without external verification. Dealer-entered means an application observation, separately subject to confirmation and method review.

The common fetch adapter uses a six-second HTTP timeout, at most two attempts, response shape validation and persistent cache records. Retryable 429/5xx responses receive a short bounded pause before retry. On final failure, a valid saved payload is returned as cached with its original retrieval time. Without cache the result is unavailable. The implementation does not promise exponential backoff or an external-service freshness SLA.

Multi-request EPA lookup retains source/status/time for each subrequest. A mixed live/cache result must not be labeled entirely fresh. Public data can be refreshed on explicit action; there is no scheduler or background fleet enrichment pipeline.

In fixture mode the adapter performs no external call and returns an explicit demo/no-verification state. It is not a fake live response. Government API outages do not delete or change confirmed health evidence, and external descriptions never become instructions to mutate an appraisal.

Fleet-study context is not a per-VIN training dataset. Geotab publishes aggregate battery-health research; this application did not train a model on that fleet, ingest its raw records or use a fleet average as measured health for a cold-start VIN. [Geotab context](https://www.geotab.com/blog/ev-battery-health/).

<!-- pagebreak -->
# 33 System architecture and implementation choices

![Application architecture](prd-assets/architecture.svg)

The React/TypeScript client handles navigation, forms, query caching and charts. FastAPI validates requests, enforces permissions and orchestrates domain operations. Plain Python functions produce assessment and appraisal outputs; warranty rules have their own module. The frontend displays those results rather than recalculating financial or warranty values.

SQLAlchemy manages persistent transactions over SQLite by default. PostgreSQL is configurable for the same aggregate model. Explicit migration code and numbered SQL descriptions establish schema versions. The implementation uses JSON payload aggregates in a dealer-scoped records table, plus dedicated token and rate-limit tables. It is intentionally not described as a fully normalized ORM domain model.

Local adapters isolate DMS-like vehicle/visit access, public reads, file paths and OCR. The DMS adapter reads simulated records. The image store is server-managed and can be replaced by object storage later. Extraction is synchronous and bounded; assessment completes inside the confirmation transaction. No Redis, Kafka or distributed agent framework is needed for the local scope.

The frontend stack is React 19.1, TypeScript 5.8.3, Vite 6.4.6, React Router, TanStack Query, Recharts and Lucide. Styling is scoped CSS, not Tailwind/shadcn. The backend includes FastAPI 0.115.12, Pydantic 2.11.4, SQLAlchemy 2.0.40, Pillow, HTTPX, qrcode and ReportLab. Dependency manifests and lockfiles are committed.

**Trade-off:** This architecture minimizes local setup and keeps calculations testable. Global write serialization and aggregate scans are suitable for a small demo, not evidence of high-throughput dealership-group capacity. Scaling needs measured workloads, query/index design and migration planning, not merely switching the database URL.

<!-- pagebreak -->
# 34 Data model and contract coverage

Identifiers are internal and dealer-scoped; VIN is a vehicle attribute, not the sole tenancy boundary. Typed requests and selected Pydantic persisted/public contracts constrain critical fields. Not every record kind has a dedicated normalized table or complete typed response model.

| Record | Key information and implemented purpose |
| --- | --- |
| Dealer | Demo identity, timezone, units and currency metadata |
| Session | Random token, dealer, demo role and eight-hour expiry |
| Vehicle | Stock/VIN/model/year, miles, active pack, valuation/warranty inputs and revisions |
| Service visit | Vehicle association, repair-order reference, state and latest confirmed reading |
| Pack segment | Start context, predecessor, replacement evidence and verification |
| Draft/reading | Measurement, raw/normalized values, source, method, reference, date, pack and state |
| Source/attachment | Provider/provenance, URL or controlled image, retrieval/creation time |
| Event | Vehicle, date, type and internal context |
| Assessment | Method version, selected IDs, interval, rubric, warnings, trend/scenarios |
| Policy/configuration | Immutable coefficients plus current dealer-policy reference |
| Decision | Immutable assessment/policy/base/recommendation/accepted snapshot |
| Report | Immutable sanitized payload, token, version, status, expiry and integrity |
| Amendment/audit | Original correction snapshot or role/entity/action/time record |
| External cache | Validated payload, source URL, status and retrieval timestamp |

The `records` primary key includes kind, ID and dealer. `public_tokens` resolves an opaque public token to dealer/report internally. `rate_limits` stores hashed client-window counters. Schema migration tracking avoids destructive reseeding on every start.

Service visits are intentionally minimal and do not yet represent every repair-order field from the master brief. Actor IDs are role labels, not a separate verified employee entity. Rules are versioned code rather than a manager-editable warranty database. The current public response has a specific allowlist, while some staff responses remain assembled dictionaries.

**Preservation requirement:** Source readings retain original precision and units. Corrections link old/new observations. Decisions and reports carry the data needed to explain their historical state. Runtime files remain outside Git; reproducible seeds, migrations and code are committed.

A future normalized schema should preserve these semantic contracts and historical snapshots. It must not collapse them into a single mutable vehicle-health column.

<!-- pagebreak -->
# 35 Read APIs and response boundaries

The REST surface follows the current implementation rather than every suggested route in the brief. FastAPI exposes local OpenAPI documentation at `/docs`. Authentication is a server-validated cookie for staff routes; public report routes are token-based and read-only.

| Method and path | Purpose and boundary |
| --- | --- |
| GET `/api/health` | Local service status, assessment date and demo indicator |
| GET `/api/session` | Validated role/dealer and display context |
| GET `/api/vehicles` | Dealer-scoped items and total; offset/limit validation |
| GET `/api/vehicles/{id}` | Role-filtered detail, current assessment, warranty and evidence |
| GET `/api/service-visits/{id}` | Existing visit context; staff permission checked |
| GET `/api/attachments/{id}` | Private controlled image for permitted staff |
| GET `/api/reports` | Staff versions; draft visibility restricted |
| GET `/api/sources` | Source/rule/provider configuration context |
| GET `/api/vehicles/{id}/external/{provider}` | Explicit VIN, recalls or EPA lookup |
| GET `/api/public/reports/{token}` | Sanitized active snapshot only |
| GET `/api/public/reports/{token}/qr` | QR for exact report URL |
| GET `/api/public/reports/{token}/pdf` | Same snapshot rendered as PDF |

The vehicle detail response combines information that the brief suggested could be separate Timeline, latest assessment and warranty reads. There is no need for the frontend to infer those values from raw records. At this scale the combined endpoint keeps the screen coherent, but it is not an immutable response snapshot across unrelated later requests.

Read-only staff do not receive private offer inputs and decisions. Sales VINs and evidence are sanitized server-side; public data uses an even narrower explicit schema. A supplied internal ID does not bypass the dealer lookup.

Vehicle list pagination permits limits from 1 to 100 and nonnegative offsets. Reports and some related-record collections do not yet have a full pagination interface. A future large-inventory API should expose server-side search/counts and bounded related histories.

Public reads apply rate limits even for invalid tokens. Drafts are not found publicly; expired/revoked versions are unavailable. Staff errors use useful messages and stable codes where implemented. No raw stack trace or database connection string should be returned to a user.

<!-- pagebreak -->
# 36 Mutation APIs and operation contracts

Mutation routes enforce role, dealer scope and relevant version/idempotency checks. Most accept typed Pydantic request models. Business validation errors stop the operation instead of partially applying a source value.

| Method and path | Required action |
| --- | --- |
| POST `/api/session` | Choose an allowed demo role when demo login is enabled |
| POST `/api/session/logout` | Invalidate the current session |
| POST `/api/uploads` | Validate and store a permitted image |
| POST `/api/attachments/{id}/extract` | Explicitly invoke configured OCR |
| POST `/api/service-visits/{id}/capture-drafts` | Store an editable candidate reading |
| POST `/api/capture-drafts/{id}/confirm` | Atomically confirm evidence and complete assessment |
| POST `/api/readings/{id}/exclude` | Manager reasoned exclusion with revision check |
| POST `/api/readings/{id}/supersede` | Manager correction preserving the original |
| POST `/api/settings/appraisal-policy` | Create a new immutable policy version |
| POST `/api/vehicles/{id}/valuation` | Save base/provenance/inclusion inputs |
| POST `/api/vehicles/{id}/warranty` | Save reviewed vehicle applicability inputs |
| POST `/api/vehicles/{id}/identity` | Explicit identity resolution |
| POST `/api/vehicles/{id}/epa-match` | Validate and save selected full EPA record |
| POST `/api/vehicles/{id}/appraisals` | Accept or override with saved inputs and operation ID |
| POST `/api/vehicles/{id}/reports` | Create immutable preview/version |
| POST `/api/reports/{id}/publish` or `/revoke` | Explicit manager publication-state change |

Acceptance and override share one endpoint; the optional amount distinguishes an override. Extraction runs against an attachment.

Typical outcomes include 401 for missing/expired session, 403 for permission/origin failure, 404 for unavailable scoped objects, 409 for stale or conflicting operations, 410 for expired/revoked public reports, 422 for invalid inputs, 429 for public rate limit and sanitized 503 for a retryable database failure.

Confirmation returns a completed status only after its work is performed within the transaction lifecycle. The UI must not say “assessment updated” on an extraction result or draft save. Repeat requests reuse recorded outcomes where supported; mismatched operation-key reuse is rejected.


<!-- pagebreak -->
# 37 Authentication, tenancy and privacy controls

The application deliberately implements local demo sessions instead of pretending to have enterprise login. A permitted role creates a server-side session with a random token, dealer scope and eight-hour expiry. The cookie is HttpOnly and SameSite Strict; Secure is configuration-dependent. Missing or expired session metadata fails closed.

A client-side label cannot grant permission. Capture/upload/extraction requires technician or manager permission; policy changes, evidence review, appraisal decisions and publication require manager permission. Object lookup includes dealer scope. Cross-dealer tests use matching IDs to ensure that VIN or object ID alone does not bypass authorization.

Mutating staff requests with an Origin header are checked against configured local/public origins. The development app normally uses Vite's same-origin API proxy. This is not a complete production CSRF, reverse-proxy or identity architecture. Production HTTPS, trusted origin configuration, named users, login abuse controls and security review need separate design.

Private images use generated hash filenames and an allowlisted path pattern. The server verifies file size, actual image format and pixel count, then re-encodes the content. Attachment access is checked by dealer and role; public reports do not contain raw attachment URLs. Shared byte-identical file storage does not remove the dealer-scoped attachment authorization record.

Public visitors receive only a sanitized immutable report. Rate limits use a hashed direct client address and a minute window in the database. Behind a proxy, trusted client-IP handling must be explicitly configured; otherwise many visitors may share one observed address. No enterprise availability or certification is claimed from these controls.

**Privacy follow-up:** Local browser drafts can contain entered notes and remain useful after session expiry. Shared-terminal retention and clearing rules require policy before production. The build has no customer messaging, contact import or analytics collector, which reduces unnecessary data handling but does not replace a formal retention assessment.

Environment secrets, databases, runtime uploads, dependency directories and compiled local OCR binaries are excluded from Git. Public source code includes labeled fixtures, documentation and test reports, not working private uploads. The initial Git push was checked for common credential patterns; that scan is not a comprehensive security audit.

<!-- pagebreak -->
# 38 Transactions, concurrency and failure recovery

Consistency matters at the moment a reading or offer is accepted. Two quick taps or a browser retry must not create two independent observations, two conflicting accepted decisions or duplicate versions that appear intentional.

SQLite writes use `BEGIN IMMEDIATE`. PostgreSQL mutations acquire a transaction-scoped advisory lock with a five-second lock timeout. This deliberately serializes aggregate changes so existence checks, deduplication, revision validation and writes remain atomic. It favors correctness and simplicity over high write throughput.

Confirmation stores the reading, source, service-visit update, vehicle revision, assessment and audit event together. If a transaction fails, the application should not show a new Timeline point with missing source metadata. A sanitized 503 error preserves the user's entered values and suggests retry. Database exception details are not exposed.

Appraisals compare evidence, policy and decision revisions before acceptance. Report creation assigns a per-vehicle version under the serialized mutation path. Operation IDs store or identify outcomes; the same request can be retried, while different input under the same identifier produces a conflict.

Public rate-limit counters use an atomic upsert with a returned count. The counter transaction persists even if the token is invalid, so failed lookups do not evade rate accounting. Multiprocess tests check this behavior across both database dialects.

The browser preserves unfinished capture fields and attachment metadata. On a lost confirmation response it reuses the known server draft rather than submitting a new observation. Session expiry triggers sign-in recovery and retains the user's draft. Query invalidation then loads the authoritative saved result.

**Known boundaries:** Filesystem writes and database transactions are not one distributed transaction; orphan-image cleanup is not a general implemented job. Upload metadata and extraction concurrency are simpler than decision transactions. The application has no durable asynchronous extraction queue, background retry worker or production backup schedule.

The test suite covers competing confirmation/decision/report requests, separate drafts representing the same observation, immutable snapshots, rollback and rate accounting. Passing these finite tests supports the chosen local consistency model; it is not a proof of correctness under every deployment topology.

<!-- pagebreak -->
# 39 Visual system and reference decisions

The latest owner instruction selected three screenshots: a white/green desktop banking dashboard and two clean mobile banking interfaces. The redesign borrowed hierarchy, spacing, rounded sections and navigation patterns while retaining Battery Timeline's domain and original identity. It did not reproduce logos, card numbers, banking actions or decorative imagery.

| Element | Implemented direction |
| --- | --- |
| Desktop shell | White 232 px sidebar; light workspace; compact header |
| Navigation | Teal active item; meaningful icons and labels; compact tablet rail |
| Mobile navigation | Four labeled destinations fixed at the bottom |
| Primary accent | Dark teal around `#007E72`, with darker interactive states |
| Canvas and cards | Pale neutral canvas, white cards, thin borders, restrained shadow |
| Summary | Prominent teal health card; observation and evidence label nearby |
| Typography | Local/system sans-serif stack; tabular numerals; clear title/body/support hierarchy |
| Controls | Rounded inputs/buttons, visible focus, large mobile touch targets |

The earlier master brief called for a charcoal sidebar. The owner's later screenshot instruction superseded that frontend direction. Teal remains consistent across desktop and phone rather than changing the brand to blue only on mobile. Supporting text was tested for contrast; a first-pass pale label on teal failed and was lightened before the final passing scan.

The queue remains a workflow surface, not an analytics dashboard. Its compact workflow strip has no invented performance count. Vehicle cards show genuine backend values; the large number is an interval, not a decorative balance. Appraisal detail remains expandable so the normal decision view is readable.

The UI uses ordinary product language: Battery health, Evidence quality, Warranty information, Review the reading and Why this estimate. Provider details, raw transcript and pricing assumptions appear where they help review, not as model/token/debug information.

The font stack names Inter with system fallbacks; no proprietary Tekion Sans asset or remote font dependency was added. Lucide supplies code-based icons. Transitions are restrained and reduced-motion preferences are respected.

Implementation is shared CSS and existing React components. The redesign added no new runtime package, templating service or external design asset dependency.

<!-- pagebreak -->
# 40 Accessibility, responsive behavior and state quality

The build targets WCAG 2.2 AA practices while treating formal conformance as unverified. Accessibility is part of task completion: a user must be able to find a vehicle, inspect evidence, enter a reading and understand a save failure without relying only on color or hover.

Implemented practices include visible focus states, labeled navigation, proper form labels, status/error announcements, text labels with badges, large key touch targets, reduced-motion CSS, and a textual evidence alternative to chart positions. Public reports provide an accessible link beside the QR rather than requiring camera use.

The redesigned interface was inspected at 1440 px desktop, 768 px tablet and 390 px phone widths. Phone vehicle rows become separate cards; search takes a full row above two filters; forms use a single column. Bottom navigation and the capture confirmation bar are offset so their hit areas do not overlap. Input text is 16 px on mobile to reduce focus zoom in common phone browsers.

Automated axe scans cover demo sign-in, desktop queue, desktop Timeline/appraisal, settings, mobile capture, mobile queue and mobile public report. The final recorded scans have zero violations among enabled WCAG A/AA rules. Some chart/occluded-content contrast analysis remains inconclusive; zero automated violations is not a certificate.

The Chromium touch test and WebKit journey exercise actual routing, manual input, confirmation, appraisal, report/QR and pack boundaries. New assertions check visible mobile navigation, nested-route active state, manual-first selection and confirmation/nav separation. These are emulated touch environments, not actual device camera/keyboard trials.

**Remaining acceptance:** VoiceOver or NVDA operation across the full workflow, software keyboard behavior on a physical phone, zoom/large-text review, mobile camera permissions, long vehicle names and reduced-motion inspection. The chart's complete screen-reader semantics deserve a focused usability review even though textual records are available.

Recoverable error states must preserve entered values. Disabled operation controls should reflect uploading/extracting/saving rather than an artificial “AI thinking” delay. Important evidence warnings remain inline. There is no nonfunctional language selector or implied multilingual support.

<!-- pagebreak -->
# 41 Seed inventory and demonstration scenarios

The seeded inventory is synthetic and deterministic: 24 patterned vehicles plus two additive warranty examples, for 26 total. Models cycle through Chevrolet Bolt EV/EUV, Ford Mustang Mach-E and Hyundai Ioniq 5, using 2023/2024 years. The display dealer, Northline Motors, is demo context, not a participating customer.

| Scenario | How it is demonstrated | Important interpretation |
| --- | --- | --- |
| Stable history | Vehicle 1, EV-2401; comparable readings over 625 days | A new confirmed reading updates current assessment |
| Cold start | Vehicle 2 and repeated pattern examples | No vehicle evidence means no fabricated measured health |
| Conflicting high value | Vehicle 3 and repeated examples | Review warning; no automatic premium certainty |
| Pack replacement | Vehicle 4 and repeated examples | Separate old/new curves and current-pack calculation |
| Unknown in-service date | Patterned records with missing start | Time coverage remains unknown |
| Stale evidence | Older patterned reading dates | Freshness warning lowers quality and widens interval |
| Battery included in base | Every eighth patterned example | No second adjustment/reserve |
| Near mileage warranty limit | EV-2425 | 500 miles remaining under reviewed demo applicability |
| Missing warranty eligibility | EV-2426 | Unknown application despite model-rule support |
| Charge trap | Labeled sample-charge image and negative browser case | OCR/confirmation does not turn charge into health |

Duplicate confirmation, mixed kilometers/miles, out-of-sequence odometer, revised evidence after publication and other edge cases are principally created by tests or the demo actions rather than all appearing as distinct initial inventory cards. This distinction prevents overstating seed completeness.

Dates for historical readings are relative to the configurable assessment clock. Demo mode defaults to Nov 16, 2026. UTC creation times reflect the actual operation. The fixed date makes the jury sequence repeatable, but a long-lived demo should review fixed absolute in-service dates when changing its clock.

Startup seeds an empty database and adds missing supplemental examples without overwriting existing records. It does not reset each time. The explicit development reset deletes demo records/tokens after confirmation and retains image files. Users should preserve any wanted work before running it.

A scenario selector is available in the queue. It is visibly demo-oriented and never claims to be a real partner task feed. No larger 300-vehicle performance dataset or anonymous production sample was used.

<!-- pagebreak -->
# 42 Domain and API verification coverage

The backend test suite contains 37 test functions across workflow and reliability files. Recorded runs passed against isolated SQLite records and an isolated PostgreSQL 18.6 schema. The same tests across two databases are not 74 distinct product requirements; they exercise dialect behavior under the same scenarios.

| Test area | Behavior covered |
| --- | --- |
| Measurement guard | SOC rejection, draft non-effect, value/date/basis validation |
| Comparability | Same-day grouping, conservative source allowance, incompatible methods/references |
| Trend and pack | No single-reading trend; pack separation; software event does not clear conflict |
| Evidence lifecycle | Duplicate tests/photos, raw-unit preservation, exclusions and supersession |
| Appraisal | Versioned policy, inclusion guard, preserved recommendation and stale-decision rejection |
| Warranty | Exact rules, unknown inputs, independent known headroom and expiry boundaries |
| Public reports | Sanitized payload, immutable versions, publication retry, expiry/revocation |
| Authorization | Role restrictions, private attachments, same-ID cross-dealer isolation |
| Public adapters | Failed reads, partial vPIC, EPA ambiguity and truthful cache behavior |
| Reliability | Competing requests, lost outcomes, multiprocess counters and rollback |

Meaningful edge cases include a detected VIN in an uploaded image that differs from the visit vehicle, an active pack changing after draft creation, boolean/non-finite imported values, malformed dates, a same-day median that differs from the latest raw observation and a base price already incorporating battery health.

Reliability tests launch competing confirmation, decision and publication requests. They also create two drafts representing the same observation and check deduplication. Four processes exercise the public request counter. Database failure tests check both rollback and sanitized error responses.

Tests use disposable records. A PostgreSQL test URL causes a unique schema to be created and only that schema to be removed; the working database URL is not implicitly reused as the test target. This separation protects the user's local demonstration records.

**Limit:** Tests establish expected software behavior under explicit fixtures. They do not validate the chosen dollar coefficient, source uncertainty allowances, legal applicability of every warranty or accuracy of every OCR layout. Those are separate evidence/acceptance questions.

Test commands and files are committed so a continuing engineer can reproduce the checks rather than relying on a narrative claim alone.

<!-- pagebreak -->
# 43 Browser, visual and environment verification

The latest frontend revision passed ten Chromium browser tests and one focused WebKit touch journey. The browser suite uses isolated backend/frontend ports 8001/5175 and a disposable database. It does not modify the working application records used for the live demo.

The critical journey opens a vehicle, enters a charge value and observes rejection, confirms a health reading, sees the updated vehicle, accepts an appraisal, creates/publishes a report, opens its public page and downloads the PDF. Other journeys cover actual local OCR, correction, sales privacy, policy/warranty changes, session recovery, lost confirmation response and keyboard access to sources.

Screenshots were actually inspected at 390, 768 and 1440 px. The latest design pass fixed narrow mobile filters and low-contrast summary text. WebKit screenshots confirm the touch-emulated capture layout. The first accessibility run failed on pale summary text; the corrected version passed the full Chromium suite and its scans.

| Check | Recorded result | Qualification |
| --- | --- | --- |
| Backend SQLite/PostgreSQL | 37 tests passed on each | PostgreSQL 18.6; isolated schema |
| Chromium workflow suite | 10 passed after UI refresh | Local test environment |
| WebKit touch journey | 1 passed after UI refresh | Emulation, not physical iPhone |
| Automated accessibility | Seven screens, zero enabled-rule violations | Some checks inconclusive; manual review pending |
| TypeScript/build/format | Passed | Current frontend baseline |
| PDF snapshot and QR | Passed for two-page sample | Prior renderer verification; unchanged during UI refresh |
| Clean dependency install | Passed in disposable same-machine copy | Not a second-machine installation |
| Live public-data smoke | Successful reads and cached fallback | Historical retrieval; not perpetual availability |

One Starlette/anyio TestClient deprecation warning was recorded in backend verification. It was not a failing product check. The latest UI build did not rerun every backend experiment because it changed presentation and capture selection, not domain code; browser/API integration remained exercised.

No production load test, customer pilot, physical diagnostic comparison, formal security audit or accessibility certification was performed. The PRD preserves these boundaries alongside the successful engineering checks.

<!-- pagebreak -->
# 44 Setup, configuration and operating instructions

The tested development environment uses Python 3.13 and Node 22. A fresh checkout can install pinned dependencies and start both local services using the repository scripts.

```sh
python3 -m venv .venv
.venv/bin/pip install -r apps/api/requirements.lock
npm ci
./scripts/start.sh
```

The frontend opens at `http://localhost:5173`; local API documentation is at `http://localhost:8000/docs`. Choose a seeded manager, technician or sales session. If ports are already occupied by the running preview, use that preview or stop the known process before starting another instance.

| Variable | Purpose/default |
| --- | --- |
| DATABASE_URL | SQLite `data/battery.db`; optional configured PostgreSQL |
| DEMO_MODE | Demo login and fixed assessment clock; defaults true |
| ASSESSMENT_DATE | Repeatable demo date, default 2026-11-16 |
| DATA_MODE | `fixture` by default; `live` enables public reads |
| PUBLIC_BASE_URL | Exact base for QR/report links |
| WEB_HOST / WEB_PORT | Frontend binding; loopback/5173 by default |
| TESSERACT_BIN | Optional absolute OCR executable path |
| COOKIE_SECURE | Secure-cookie setting for appropriate HTTPS deployment |

`.env.example` documents names and safe defaults. Environment values must be supplied to the process; the code does not include a dotenv loader that automatically imports a copied file. On macOS, `./scripts/build-ocr.sh` compiles the included Vision adapter. Other systems may configure Tesseract, whose execution remains unverified here.

SQLite records and uploads are durable local data and excluded from Git. Reset is explicit: `.venv/bin/python -m scripts.reset --confirm-demo-reset`, with the working backend stopped first. This is a development action, not a routine start step.

Optional PostgreSQL instructions are in README. The supplied Compose service uses PostgreSQL 17.5, while actual local verification used 18.6 because Docker was unavailable. A trusted-LAN phone demo can bind the frontend deliberately and set a reachable PUBLIC_BASE_URL. Do not present the demo role picker as safe public production authentication.

Backups, restoration drills, secret rotation, production hosting and monitoring are future operating requirements.

<!-- pagebreak -->
# 45 Four-minute demonstration and pitch

**Opening statement:** “Battery Timeline carries battery evidence from a service visit into a trade-in decision and a buyer report. This is an independent Tek-Qubit concept inspired by dealership workflows, using synthetic inventory.”

**0:00–0:40 — Start with the queue.** Show the selected action segment, actual counts and stock search. Open EV-2401 through All vehicles or `/vehicles/1`. Point out the difference between the estimate and the last recorded value. Explain that charge level is not battery health.

**0:40–1:35 — Capture one observation.** Open Add reading. Select battery health, enter 91%, Nov 16, 2026, 28,500 mi and OEM diagnostic tool, and review method/reference. Confirm. Open updated appraisal and show the new saved point and recalculated assessment. Use a fresh isolated demo database or documented reset between repeated demonstrations; do not alter a reading merely to evade duplicate detection.

**1:35–2:20 — Explain the decision.** Open Why this estimate and the pricing assumptions. Identify the dealer starting value, battery-inclusion status, adjustment and reserve. Accept the appraisal, or show that an override needs a reason. The saved decision includes the exact inputs used.

**2:20–2:50 — Demonstrate restraint.** Contrast a cold-start vehicle and a conflicting history. Missing readings do not create a fleet-average estimate. An unexplained high reading triggers review. If time allows, show the separate curves on the replacement-pack example.

**2:50–4:00 — Complete the buyer handoff.** Return to the original vehicle, preview and publish a report. Open the public page, show masked VIN and absent internal pricing, then download the PDF. Explain that the QR identifies this version and that later evidence requires a new version. Revocation can demonstrate the unavailable state.

**Optional technical proof:** Upload the labeled charge fixture and show that actual OCR does not classify it as SOH. The health fixture proposes fields only; a person must confirm them.

**Claims to avoid:** Official Tekion integration, independent certification, trained-on-fleet accuracy, guaranteed resale premium, exact remaining battery life or live verification of synthetic VINs. The presentation succeeds by showing completed actions and honest limits, not by overstating AI.

<!-- pagebreak -->
# 46 Gap register and unresolved risks

The earlier approximately 99% estimate refers to the working local demonstration. It is not a weighted requirements audit. The following gaps remain material when comparing the implementation with the full master brief or a production product.

| Gap/risk | Current treatment | Required follow-up |
| --- | --- | --- |
| Real-phone capture/keyboard | Chromium/WebKit emulation only | Physical-device camera, focus and recovery acceptance |
| Screen-reader usability | Labels, keyboard checks and axe | Full VoiceOver/NVDA journey and chart review |
| Employee identity | Seeded server-validated roles | Named identity, provisioning, permissions and session hardening |
| Inventory scaling | UI filters fetched default page | Server-side search/counts and pagination controls |
| Complete audit contract | Role/action/time plus rich selected snapshots | Universal actor IDs, change references and correlation strategy |
| Warranty breadth | Few exact-year rules; Hyundai provisional | OEM clarification and reviewed rule expansion |
| Replacement authoring | Seeded segments/events | Installation evidence and event-entry/integration workflow |
| Pricing/health calibration | Explicit illustrative coefficients | Empirical validation before accuracy/value claims |
| Deployment/operations | Local scripts; no public release | Backups, monitoring, restore drills and hosted security review |
| Provider portability | macOS OCR tested | Tesseract and second-machine/OS acceptance |

Further differences include no speech capability, contextual assistant or independent-test task; no remote paid vision provider; no diagnostic-PDF upload; no universal structured extraction schema beyond the implemented parser/request validation; no full policy approval matrix or scheduled effective dates; and no large seed generator.

The “newer evidence” indicator currently follows vehicle revision changes, so it can include valuation/warranty/identity changes. The current near-expiry seed is near mileage only. Local browser draft retention needs a shared-terminal policy. Normal-mode assessment date uses server date rather than a fully configurable dealer-date clock. These should be tracked as specific behaviors, not lost inside a generic remaining-percent label.

None of these gaps justifies inventing an integration, warranty rule or certainty. Priorities should follow the next real use: presentation-machine acceptance first, then controlled dealer pilot needs. Production work is a separate scope with explicit acceptance gates.

<!-- pagebreak -->
# 47 Roadmap and prioritized backlog

The next stage should improve evidence and usability before adding breadth. No dates, staffing budget or commercial launch commitment have been approved; the sequence below is a proposed product roadmap.

**P0 — Demonstration acceptance:** Run the four-minute sequence on the presentation machine; test an actual phone with a reachable report URL; use VoiceOver/NVDA; verify keyboard focus and long-form recovery; install from lockfiles on a second machine. Resolve observed failures and record artifacts. Acceptance means the demonstrated workflow is usable in the intended environment, not just on a developer laptop.

**P1 — Requirement completeness:** Add server-backed queue pagination/search/counts, an honest empty-inventory state, clearer change-category flags, a near-both-warranty-limits seed and configurable dealer date/time presentation. Improve evidence exclusion explanations and source/pack detail in chart inspection. These changes should retain the existing API/domain safeguards.

**P1 — Evidence operations:** Provide manager workflows for documented pack installation and service-event authoring, including a source reference and permissions. Expand original-reading capture context without making technicians invent missing inputs. Define retention and cleanup for local drafts and orphan images. Do not introduce automatic warranty resets as part of this convenience work.

**P2 — Controlled pilot readiness:** Replace demo roles with approved employee identity, define retention/backups, add useful monitoring and run restore drills. Review tenant isolation under the actual deployment topology. Test public report rate limits behind the chosen proxy. Measure task completion and explanation quality with dealer staff before promising productivity gains.

**P2 — Measurement and policy evidence:** Review additional OEM/model-year warranty documents; obtain Hyundai clarification; investigate method comparability with actual diagnostic evidence. Calibrate or revise illustrative uncertainty/pricing assumptions only with an appropriate dataset and evaluation design.

**P3 — Optional capabilities:** Voice capture with a real provider, an evidence-citing assistant or simulated test tasks can follow core acceptance. Any assistant must read saved numeric outputs and prepare actions without autonomously approving an offer or publishing a report.

**Integration gate:** An approved Tekion/APC implementation requires actual documentation, credentials, identity/tenant mapping, event contracts and reconciliation agreements. The current adapter boundary is a starting point, not proof of compatibility. Outbound messages or paid orders require their own scope and explicit authorization.

<!-- pagebreak -->
# 48 Requirements traceability and acceptance summary

The table maps the major requirements to implementation evidence and known limits. “Exercised” means a recorded check exists, not a guarantee that every possible input or device is covered.

| Requirement | Implementation evidence | Acceptance status |
| --- | --- | --- |
| Service-to-report continuity | Capture, detail, decision and report routes | Exercised end to end |
| Durable confirmed records | SQL aggregates, migrations, upload store | Exercised locally |
| No SOC as health | Measurement enum, confirmation guard, OCR parser | API/browser negative cases |
| No draft influence | Separate draft/reading kinds | Domain/API coverage |
| Pack/method-aware assessment | `domain.py`, pack records | Domain tests and two-curve browser check |
| Independent evidence count | Daily median/grouping | Duplicate/correlation tests |
| Trend gating | Three dates, 183-day span, warning gate | Domain coverage; conditional only |
| Exact/unknown warranty | `warranty.py`, applicability inputs | Reviewed limited combinations; broader support pending |
| No double price adjustment | Included status and policy calculation | API/browser coverage |
| Immutable manager decisions | Snapshot, revisions and operation ID | Concurrency and lifecycle checks |
| Privacy-safe publication | PublicReport schema and token routes | API privacy and browser handoff |
| QR/PDF consistency | Shared payload, qrcode/ReportLab | Native sample verification |
| Live/cache/fixture integrity | Public-data adapters and smoke artifact | Historical live probe plus outage fallback |
| Role/dealer protection | Server session and scoped record lookup | Cross-role/dealer tests |
| Responsive reference theme | Main React views and CSS | 390/768/1440 visual inspection |
| Accessibility | Semantic controls, text alternatives, axe | Automated checks passed; human review pending |
| Production identity/integration | No implementation claimed | Separate future scope |

The relevant source areas are `apps/api/app/`, `apps/web/src/`, `apps/api/tests/`, `tests/` and `scripts/`. Recorded artifacts live in `docs/`. The committed baseline is `2ab252f`; this PRD is a subsequent documentation artifact and does not imply a second GitHub push.

Acceptance is strongest where domain invariants and browser consequences are both exercised. A release checklist must still separate software behavior, device usability, measurement validity, vehicle-specific warranty applicability and commercial validation. One green software status cannot establish all five.

<!-- pagebreak -->
# 49 Sources and implementation evidence

**Repository baseline:** [Battery Timeline commit 2ab252f](https://github.com/sneharc16/tekion/tree/2ab252f3a10763db49fdc055654fcc3a3e72dbcf). Implementation facts in this PRD were checked against the source and existing artifacts. The original full master brief is in the owner's conversation rather than a separate committed prompt file.

**Public company context:** [Tekion platform](https://www.tekion.com/), [Digital Service Experience](https://www.tekion.com/products/arc/dse) and [About Tekion](https://www.tekion.com/about-us). Reviewed Nov 17, 2026 for public context only. The specific NADA 2026 blog URL supplied in the brief was not accessible in this review. Official hackathon rules/category assignment were not verified.

**Manufacturer sources:** [2023 Ford BEV Warranty Guide, fifth printing](https://www.fordservicecontent.com/Ford_Content/Catalog/owner_information/23MYUS_Ford_MachE_WTY_V5.pdf), relevant printed pp. 6–7, 10, 18–20; [2023 Chevrolet Warranty and Owner Assistance booklet](https://contentdelivery.ext.gm.com/bypass/gma-content-api/resources/sites/GMA/content/staging/MANUALS/5000/MA5698/en_US/5.0/23_CHEV_WM_en_US_U_16451727B_2022AUG29_Rvsd1.pdf), printed pp. 5, 7, 12; [2023 Hyundai Owner's Handbook and Warranty Information](https://sweb-owners.hyundaiusa.com/content/dam/hyundai/us/myhyundai/manuals/factory-warranty/2023/2023-Hyundai-Owners-Warranty-Information-Handbook.pdf), printed pp. 18, 23–24. Application review status is recorded in `docs/warranty-source-review.md`; Hyundai remains provisional.

**Public-data references:** [NHTSA vPIC API](https://vpic.nhtsa.dot.gov/api/), [NHTSA datasets/APIs](https://www.nhtsa.gov/nhtsa-datasets-and-apis), [FuelEconomy.gov web services](https://www.fueleconomy.gov/feg/ws/). `docs/public-smoke.json` records retrieval URLs/timestamps and fallback results from the actual probe.

**Fleet-study context:** [Geotab battery-health research](https://www.geotab.com/blog/ev-battery-health/). Context only; no raw fleet dataset, per-VIN training or calibrated uncertainty is claimed.

**Local evidence:** `docs/build-status.md`, `methodology.md`, `product-scope.md`, `integration-boundaries.md`, `interface-direction.md`, `demo-script.md`, `accessibility-results.json`, `clean-install.json`, `pdf-verification.json` and the responsive screenshots. Test implementation is in `apps/api/tests/` and `tests/`.

**Design references:** Three screenshots supplied by the owner on Nov 17, 2026: Fireart desktop banking dashboard, Supitar mobile banking and Korsa/Wallpay mobile banking. Their visible design patterns informed the original frontend; their authors' branding and banking content were not included. Product screenshots in this PRD are from the implemented app, not those references.

<!-- pagebreak -->
# 50 Glossary and continuation handoff

| Term | Meaning in this project |
| --- | --- |
| SOH / battery health | Usable capacity relative to the relevant reference, by method |
| SOC / state of charge | How full the battery is now; not health |
| BMS | Battery management system; a source of capacity estimates |
| Pack segment | Evidence partition for one physical pack period |
| Independent date | One daily grouped observation for the evidence rubric |
| Interval-v1 | Current deterministic allowance/trend method version |
| Evidence quality | Limited/moderate/strong product rubric, not statistical confidence |
| Base appraisal | Dealer/synthetic starting value with provenance |
| Policy version | Immutable set of illustrative pricing assumptions |
| Decision snapshot | Saved recommendation, accepted amount and inputs |
| Report snapshot | Immutable sanitized buyer payload for one version |
| Opaque token | Unguessable public lookup key, not an internal vehicle ID |
| Supersession | Correction that retains the original and links a replacement |
| Idempotency | Safe repeat request without a second unintended outcome |
| Curated source | Reviewed document/rule, distinct from a live API result |
| Simulated DMS | Local boundary for vehicle/visit/event/appraisal access |

**What is ready to continue:** The runnable source, dependency locks, migrations, deterministic fixtures, local start/reset scripts, provider boundaries, automated tests and latest responsive UI are committed on GitHub. The code baseline for this PRD is `2ab252f`, with no production integration implied.

**Where to start:** Read README and `docs/build-status.md`, run the application, then follow `docs/demo-script.md`. For domain changes, read `domain.py`, `warranty.py` and `docs/methodology.md` before altering assumptions. For UI changes, preserve server-authoritative values, source visibility and the reference-led light/teal design.

**Next concrete step:** Complete presentation-machine, real-phone and assistive-technology acceptance, recording failures and resolutions. Do not use the approximately 99% estimate to skip these checks or to characterize the product as certified or production-ready.

Future contributors should preserve historical readings, accepted decisions and published versions; version changed assumptions; keep synthetic and live provenance explicit; and update this PRD when scope changes. The objective remains one coherent, explainable service-to-appraisal-to-buyer workflow.
