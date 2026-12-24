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

## Local execution

Historical evidence routes above remain GET-only. The following routes accept
registered original positions and return local execution state.

| Route | Result |
| --- | --- |
| GET /api/local/capabilities | Per-model and per-method availability and execution limits. |
| GET /api/local/originals | Eligible position, category and label with search and pagination. |
| POST /api/local/jobs | Submit a JSON object with model, position and operation. Returns 202. |
| GET /api/local/jobs/{job_id} | Poll job state and retrieve results. |
| DELETE /api/local/jobs/{job_id} | Request cancellation. |
| GET /api/local/jobs/{job_id}/report | Download a completed job as JSON. |

Use model ID `cic2017-full-mlp` and operation `predict`, `shap` or `lime`. Check the
local OpenAPI schema for query parameters and response fields. SHAP and LIME
results include experimental status and per-result quality measurements.

## Capability readiness

GET /api/health is a liveness check. GET /api/readiness returns 200 only
when the local viewer and inference are both ready.

| Endpoint | Returns 200 when |
| --- | --- |
| GET /api/readiness/viewer | The frontend build and all catalog evidence are available and the evidence hashes verify. |
| GET /api/readiness/inference | The local model capability is qualified, the observation registry is valid with unique positions, and the bound checkpoint, preprocessor and original test partition verify. |
| GET /api/readiness/shared | Reserved for shared deployment readiness. The local application returns 503. |

A capability whose checks fail returns 503. Inference readiness checks the
registered local inputs without deserializing the model or running a job.
Viewer status can be healthy while inference is unavailable.
