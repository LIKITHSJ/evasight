# Evasight application architecture proposal

## First milestone

Build a read-only dashboard for verified research outputs. Use React and
TypeScript for the interface and FastAPI for a Python artifact service,
subject to deployment review. Read from an immutable artifact mount.
Historical, conservative sensitivity, and Phase 5 exploratory records each
carry their own experiment identifier, source version, and provenance.

## Data and API contracts

- A versioned manifest supplies experiment ID, release and model identifiers,
  feature order, score semantics, condition and seed definitions, input and
  output hashes, and limitations. The service resolves artifact IDs through
  this manifest and verifies file digests before publication.
- `GET /v1/experiments` lists published experiment summaries.
  `GET /v1/experiments/{id}` returns validated metadata and output availability.
- `GET /v1/experiments/{id}/observations` accepts epsilon, group, category,
  and pagination filters. Rows carry a stable observation key, both score
  types, group labels and units.
- `GET /v1/experiments/{id}/observations/{row_id}` returns paired feature
  attribution vectors, condition metadata, completeness diagnostics, and
  seed summaries. Unknown identifiers return 404, invalid filters return 422,
  and a failed integrity check makes the affected experiment unavailable.
- `GET /v1/experiments/{id}/figures` lists allowlisted figure IDs and file
  formats. Browser requests use those IDs to fetch immutable assets.

Define JSON nulls for undefined metrics, explicit numeric epsilon, distinct
calibrated and raw probability fields, and documented pagination. Keep the NPZ
and CSV files on the service side for this milestone.

## Dashboard pages

An experiment catalog shows scope, model, and version. An experiment overview
shows group counts, metric definitions, cohort limitations, and selectable
budget. A paired-observation page aligns clean and transformed attributions
by feature and shows the two score types, completeness, and seed variability.
A provenance view shows verified file references and reproducibility metadata.

## Integration tests

Check a manifest with a bad digest, unknown route IDs, invalid filters,
pagination, null metrics, and stable row and feature order. Use a small
versioned fixture to verify that a selected observation renders the same
attributions and raw/calibrated labels as the service contract. Include
accessibility, empty-state, and artifact-availability checks.

## Later inference milestone

Put CPU model inference behind a separate service boundary, with allowlisted
PyTorch and XGBoost model/preprocessor combinations, a versioned feature
schema, upload validation, request limits, and tests for score agreement.
If separately approved, support SHAP or LIME via bounded explanation jobs
with explicit background, version, seed, and output provenance. Keep
application-generated outputs in a separate location from research artifacts.
Deployment and authentication choices remain open. This proposal adds no
application source or dependencies.
