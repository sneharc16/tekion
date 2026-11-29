# scan-log-v1 · deterministic evidence proposals

Status: active local rules, not a learned model. Pure Python CSV parser; no network, paid API, pandas or NumPy. Supports two explicitly named column presets and manual mapping. CSVs are limited to UTF-8, 5 MB, 200,000 rows, 64 unique columns; binary/control characters and inconsistent row widths are rejected. Text/formulas are never evaluated. There is no CSV re-export endpoint; any future export must neutralize spreadsheet-leading formula characters.

Reported BMS SOH is the median of the final stable window: at least three and at most ten consecutive nonmissing rows within 0.5 percentage points. This is a product assumption, not independent repeated evidence. The whole confirmed log becomes one dated reading and reused-log confirmation is rejected. Charge-labelled columns cannot be manually mapped as health. Unknown/invalid fields remain absent; no zero-value defaults are inferred. Units must come from an explicit preset or staff mapping. ISO timestamps require timezone and chronological order before proposing a date.

For monotonic charging sessions spanning at least 30 SOC points, the parser can display delta charge-energy / fractional delta SOC. It is labelled derived from BMS SOC, with error/charging-loss limitations. It never becomes health because the reviewed dealer-confirmed EPA-variant reference-capacity table is empty. Ah/current/voltage values are parseable mapped data, not silently integrated into an invented capacity estimate. No OBD hardware connection exists.

At-rest current <=2 A is an illustrative assumption. Cell spread >0.05 V and temperature spread >5°C are review hints, not fault diagnoses. Thresholds live in versioned config and do not exclude evidence or change offers.

Storage: original private CSV, content fingerprint, mapping, candidate result, actor and UTC provenance persist in a dealer-scoped record. Import is idempotent by content/vehicle/mapping. No draft is created until a person uses the values and confirms through the existing workflow. Private scan flags carry into the reading; sales and public summaries exclude them. Source “Third-party scan tool log” uses interval-v1's unchanged fallback allowance, not a new confidence weight.

Evaluation: parser/API/browser behavior is tested with watermarked-as-text synthetic fixtures in data/seed/logs. Real scan-tool export compatibility and measurement accuracy: **Not yet evaluated**. Generic preset labels must not be advertised as vendor-certified support.
