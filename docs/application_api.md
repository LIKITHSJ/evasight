# Evasight local API

Base URL `http://127.0.0.1:8765`. Routes are GET only. The local OpenAPI
schema is served at `/api/openapi.json`.

| Route | Result |
| --- | --- |
| `/api/health` | Application version and read-only mode. |
| `/api/catalog` | Dataset aggregates, model metadata and evidence states. |
| `/api/experiments`, `/api/experiments/{artifact_id}` | Evidence provenance, source commit and SHA-256 without a filesystem path. |
| `/api/results/{key}` | Verified JSON for diagnostics, performance or a projected ledger summary. |
| `/api/tables/{key}` | Global importance, archived observations or group summaries. |
| `/api/predictions` | Saved test positions, recorded classes and raw and calibrated scores. |
| `/api/reports/{report_id}.csv` | CSV for datasets, models, stability or quality. |
| `/api/documents/{document_id}` | Allowlisted research documents as plain text. |

Tables and predictions accept nonnegative `offset` and `limit` from 1 to
100. Tables optionally filter by numeric `budget`. Responses expose
`total` for the filtered collection. The reports cap export at 1,000 records
and escape text cells that spreadsheet programs may treat as formulas.
Undefined table fields remain JSON null.

Unknown identifiers or missing local files produce a 404 response where
applicable. Checksum failures produce 409, invalid query and enum values
produce 422, and a missing frontend build produces 503 on a page route.
Catalog metadata includes the states verified, missing and integrity-failed.
There is no API that accepts an input file, path, network target, or model.
