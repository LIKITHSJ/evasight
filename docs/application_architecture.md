# Evasight application architecture

Phase 7 implements the read-only milestone from the [architecture proposal](application_architecture_proposal.md).
Its branch starts at Phase 6 commit `49e9a94`, stacked on Phase 5 checkpoint
`3eaf3c899b1343379d0e14dbecc3ea776c1ec594`.

The React and TypeScript client serves nine research pages from one FastAPI
origin. TypeScript checks the frontend, and esbuild-wasm creates its JavaScript
and CSS bundles. The WebAssembly build replaced native Rollup because Windows
Application Control blocked the native package on this machine. The production
bundle requires no external script, font, or chart service.

FastAPI validates catalog and endpoint schemas with Pydantic. The registry
accepts artifact identifiers from its tracked manifest and resolves paths
under the repository artifact directory. Verified reads hash bounded bytes
before parsing JSON, CSV or the fixed prediction NPZ. The cache is keyed by
file identity metadata, expected hash and byte size. Missing files and
checksum failures have distinct responses. A file that passes hash checking
still retains its recorded scientific scope, such as historical or exploratory.

The compact catalog contains historical aggregate snapshots for all three
datasets and metadata for seven model checkpoint records. These summaries
remain available without raw Parquets or model binaries. Rows are grouped
and counted offline by the catalog builder. Runtime dataset exploration does
not query or serve the raw corpus. The API pages the archived prediction
array and exposes only allowlisted documents.

The launcher binds to 127.0.0.1, caps Uvicorn concurrency at 16, and serves
the static client. API data endpoints are read-only. No inference runtime,
file upload, arbitrary deserialization, packet capture, or operator interface
is included. See the [application readiness assessment](phase6_application_readiness.md)
for future model-parity and explanation-quality gates.

## Phase 8 execution

The Prediction and explainability workspace shares the FastAPI origin. Its client
reads model and method capability states, browses the 32 registered original
positions, and polls jobs for progress and results. Archived evidence stays
read-only. Prediction and explanation jobs run in a separate Windows process
under a job object with a 30-second deadline, a 2 GiB worker memory limit and one
active job. The execution worker verifies the bound local input files before use.
See the [security review](phase8_security_review.md).
