# Integration boundaries

`apps/api/app/adapters/local_dms.py` simulates vehicle, visit, event and appraisal access using dealer-scoped records. `adapters/files.py` owns controlled image paths. No Tekion credentials, private schemas, endpoint URLs or compatibility are claimed. A future APC adapter requires approved documentation, credentials, tenant identity, field mapping, reconciliation and idempotency agreements.

## Public reads

- [vPIC documentation](https://vpic.nhtsa.dot.gov/api/): DecodeVinValuesExtended, with API error inspection. Partial/error-bearing identity is marked for manual review. Live retrieval is distinct from verified vehicle identity.
- [NHTSA datasets/APIs](https://www.nhtsa.gov/nhtsa-datasets-and-apis): model-level recalls only. The provider spelling “MUSTANG MACH E” is mapped explicitly from the dealer model name. Neither recall applicability nor completion is inferred for a VIN.
- [EPA service documentation](https://www.fueleconomy.gov/feg/ws/): model menu → candidate family options → full selected record. AWD/RWD/battery options remain explicit. The selected record must match the menu's exact model and year/make/ID. Original EPA-rated range is never an SOH input.

Adapters use per-request timeouts, two bounded attempts, validated JSON, closed HTTP clients, persistent cache fallback and retrieval provenance. Multi-request EPA results retain each source and timestamp. Partial variant retrieval blocks selection. Fixture mode performs no external verification and is labeled accordingly. Model-family grouping suggests candidates; the dealer still verifies trim/drive/battery.

`python -m scripts.smoke_public` runs in a temporary database. `docs/public-smoke.json` records actual successful reads, eight EPA options, a full-record consistency probe, and simulated outage fallback preserving those live payloads. Its partial documentation VIN is not an inventory verification. No application vehicle is modified by this probe.

## Extraction and intelligence

The main API calls a team-owned vision service with an HMAC over the exact multipart body and timestamp; the service rejects invalid signatures, stale requests and oversized images. It runs local RapidOCR/ONNX, OpenCV quality and barcode decoding. No external AI API or LLM receives images or text. Local inprocess, Apple Vision and Tesseract are fallback providers; unavailable inference returns manual review, never fixture extraction. Remote inference is disabled in fixture mode.

`/api/attachments/{id}/analyze` stores a scoped run; `/extract` retains its legacy response. Shared rules reclassify OCR text at the API boundary. Source labels, image content and CSV cells are data, never instructions. Analysis never confirms a reading. Detector/scene tasks report missing models until actual reviewed artifacts exist. See [service protocol and hosting](../apps/vision/README.md).

Kalman inference and cohort lookup are pure Python in the main API. BLAST-Lite, weather inputs and synthetic backtests run offline; runtime reads small versioned artifacts. They never modify deterministic estimates or pricing. Climate is an explicit scenario proxy, not inferred lifetime history. No model training uses private customer data in this build.

The staff ledger merges saved evaluation summaries with bounded provider availability. A successful local benchmark is distinct from a healthy hosted provider. Assist snapshots retain the proposal reviewed by the person, even if a later analysis produces another proposal. Sales and public report schemas strip this context. Public readings disclose only manual/photo-reviewed/log-reviewed capture labels; legacy records may omit a label.

## Access and publication

Demo role sessions are server validated, expire after eight hours, and fail closed when expiry is absent. Staff and public schemas differ. Tenant identities are scoped in every record lookup; public tokens resolve a dealer internally without exposing internal IDs. Public routes are read-only, noindex, no-store, and rate-limited with atomic database counters shared across processes. Reverse-proxy IP trust is not configured; proxy deployments need a deliberate trusted-client-IP policy.

QR and PDF use PUBLIC_BASE_URL. Loopback links cannot be opened by another phone. Revocation/expiry stops active web/QR/PDF serving; already downloaded files cannot be recalled. PDF and web share one immutable snapshot. No partner appointment, email, SMS, paid order or autonomous publication exists.

## Public design references

Tekion's [home](https://www.tekion.com/), [DSE](https://www.tekion.com/products/arc/dse) and [about](https://www.tekion.com/about-us) informed the original charcoal/teal workflow design. The products index and specified 2026 blog were unavailable in the initial research pass. No proprietary wordmark or font is bundled.

## VoltVault synchronization (Nov 28, 2026)

The updated frontend includes a Vercel same-origin proxy to the separately deployed upstream API. This is not a Tekion integration. See [upstream sync](upstream-sync.md) for the exact revision, local corrections and deployment prerequisites. Signed demo sessions require an explicit private `SESSION_SECRET` for hosted use; local blank-key mode generates a process key. Production identity remains out of scope. Serverless startup now fails clearly instead of silently storing records in `/tmp`.

## Scan-log boundary

`POST /api/vehicles/{id}/scan-logs` accepts private CSV only, with optional explicit column mapping. No hardware/DMS connection is created. Original file text, proposal and provenance are retained in the existing dealer-scoped database; GET returns only the staff summary. Imports never create a draft automatically. Fixtures are synthetic, not actual vendor outputs. The source allowance remains the deterministic engine's unknown-source fallback.

Useful future export/column references (documentation only): [JejuSoul Hyundai/Kia PIDs](https://github.com/JejuSoul/OBD-PIDs-for-HKMC-EVs), [OVMS Ioniq 5 documentation](https://docs.openvehicles.com/en/latest/components/vehicle_hyundai_ioniq5/docs/index.html), [EVNotify](https://github.com/EVNotify/EVNotify) and [evDash](https://github.com/nickn17/evDash). These projects are not installed, connected, endorsed or advertised as tested presets. No code or dataset is imported from them.

## Synthetic prototype alternative

`VISION_SYNTHETIC_MODELS=true` chooses locally generated CPU ridge heads for scene/region classification when a matching local artifact exists. This is an explicitly enabled synthetic demo path, not fixture extraction: OCR and classification execute on the uploaded image. File type/size, HMAC, scoped attachment access, explicit confirmation and public allowlists remain identical. The model loader confines paths, bounds artifacts and verifies current weight bytes; the ledger attaches metrics only when evaluation and installed hashes match. Real-world training/performance is not claimed. No network/GPU/external dataset is required after optional vision dependencies are installed.
