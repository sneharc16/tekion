# VoltVault upstream synchronization — Nov 28, 2026

## Source and preservation

Imported all 115 tracked files from `https://github.com/itsvamz/VoltVault-Tekion`, main commit `75ef2d140d42151a84a256ded357cbf21ed8485c`. Reviewed the changed source, configuration, tests and documentation against the local baseline; inventoried the complete tracked tree including binary assets and unchanged dependency locks. No AGENTS.md instructions were present in either repository or applicable local parent directories. `upstream-sync-manifest.json` records every upstream file's size and SHA-256; it describes the downloaded source, not the subsequently corrected local tree.

The repositories have separate histories. Files were synchronized without replacing `.git`, changing the local `main` branch or changing `origin` (`sneharc16/tekion`). Nothing was pushed or deployed. The source comparison clone is `/private/tmp/voltvault-upstream-20261128`. A pre-update source/PRD backup is `/private/tmp/battery-before-voltvault-20261128/source-and-prd.tar.gz`; temporary directories are not long-term backups.

The existing local `.env`, database and uploads were not replaced. The original 50-page PRD PDF and Markdown were checked byte-for-byte against the backup and are unchanged. Their source generator and verification files remain. The previous build-status document is preserved as `build-status-before-voltvault.md`. The PRD describes the earlier `2ab252f` baseline and needs a separate revision if it is to describe VoltVault's additions.

## Imported behavior

- VoltVault branding, forest/cream/green styling, favicon, bundled illustrations, public landing page and role picker.
- Manager, technician and sales dashboards, inventory cards, battery gauges and charts.
- Acquisition-intake visit creation, baseline capture, baseline-only versus service-history labels, and evidence-basis fields in immutable reports.
- Evidence-gated capacity-reference crossing scenarios in vehicle detail, buyer reports and PDF, with dealer pricing reference kept internal.
- Signed sessions, optional frontend API base, same-origin Vercel proxy configuration, local `.env` loading and report PDF pagination changes.
- Upstream tests, assets, source/license files and methodology additions. Dependency manifests and lockfiles are unchanged from the local baseline; no new package installation was necessary.

## Integration corrections

- Replaced the public hardcoded fallback signing key with a random local-demo process key. Hosted/non-demo configuration requires an explicit private key of at least 32 characters. Invalid/nonfinite/expired claims and tampered signatures fail closed. Local sessions require sign-in after restart unless a persistent key is configured. This remains demo authentication; logout clears the cookie but does not revoke a copied signed token before expiry.
- Removed account-wide preview-origin trust. Browser origins are exact localhost entries, `PUBLIC_BASE_URL`, and optional explicit `ALLOWED_ORIGINS` entries.
- Removed silent serverless `/tmp` database/upload fallback. Hosted APIs need durable PostgreSQL plus persistent storage. The existing local SQLite path remains unchanged. Vercel's ephemeral filesystem is not durable upload storage; an object-store adapter is still needed for that hosting arrangement.
- Preserved the nonempty `.env.example` because upstream's example was empty; documented new configuration variables without credentials.
- Removed the misleading “by Tekion” claim, restored visible concept/demo labels, softened unsupported environmental/time claims, and relabeled 80/70 levels as illustrative capacity references rather than universal retail/warranty thresholds. The long-horizon calculation remains an imported product assumption, not a validated lifetime predictor.
- Restricted inventory sparklines to eligible current-pack evidence, 0–100% values and elapsed dates. Dashboard monthly labels are sorted chronologically, unknown health stays unknown, and limited evidence is not presented as appraisal-ready merely because an interval exists.
- Restored navigation landmarks/current states, mobile chart stacking, card-style mobile tables, appraisal input styling, image/PDF API prefixes, report loading/error/retry states, local font fallbacks and reduced-motion behavior. Disabled chart entrance animations so saved evidence appears immediately; pie segments have accessible labels.
- Removed private intake attachment references from sales summaries; preserved manager/technician permissions.
- Matched PDF/web rounding at half-value year boundaries and kept the original PRD PDF visible to Git by anchoring the upstream root-only ignore pattern.
- Fixed upstream Python lint/format errors and added regression coverage for session claims, tampering, origin checks, sales baseline privacy and the new responsive intake workflow.

## Compatibility and verification

`upstream-compatibility.json` records a test against an isolated copy of the working SQLite database. All **412 existing records** were byte-for-byte unchanged after initialization; all 26 vehicles and the report list were readable. No reset or destructive reseed was run.

Current test results are recorded in `build-status.md`. Screenshots under `docs/` are generated from disposable synthetic test data. PDF QR links in QA artifacts point to that temporary test server, not an ongoing deployment. Live government adapters were not re-probed during this import; those adapters are unchanged and historical smoke results are dated artifacts.

## Deployment boundary and next discussion

Root `vercel.json` is frontend-only and proxies `/api/*` to `https://api-git-main-vamika-mendirattas-projects.vercel.app/api/*`. It was preserved as supplied; its production environment, persistence, availability and ownership were not altered or independently verified. Local Vite proxies to the local API. No live dealership records were sent to that hosted backend during verification.

The upstream landing/dashboard emphasis and long-horizon crossing scenarios expand the original focused work-queue brief. Those product choices, production identity/storage, the PRD update and the original remaining device/OEM acceptance gaps are topics for the next discussion; this synchronization does not certify them. The upstream `.python-version` specifies 3.12; local verification uses the existing Python 3.13 environment and Node 22. PostgreSQL, Docker, another physical device and alternate OCR engines were not re-tested in this turn.
