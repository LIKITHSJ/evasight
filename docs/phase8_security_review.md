# Phase 8 local security and reliability review

- The Windows launcher binds to IPv4 loopback. Trusted hosts and development
  GET CORS are restricted. Execution mutations require the local custom header
  and accept a browser origin only when it matches the request origin.
- JSON job bodies are streamed up to 1 KiB. Only a fixed model ID, zero-based
  qualified test position and operation enum are accepted. Paths, uploaded
  records, arbitrary models and transformed counterparts are outside the API.
- The local worker verifies fixed checksums. The exact checkpoint bytes are
  loaded with PyTorch weights-only semantics. Joblib deserializes only the
  exact checksum-bound, size-capped trusted preprocessor bytes. Local users
  with workspace write access are trusted to preserve code and manifests.
- Windows Job Objects provide 2 GiB interactive committed-memory limits and
  kill-on-close. A 30-second wall deadline and peak working-set check provide
  additional limits. One running job is allowed, with no pending queue.
  Cancellation, server teardown, or a guard failure terminates the worker.
  A disconnected client can leave at most one bounded job running until its
  deadline. Completed jobs expire after 15 minutes and the cache holds at most 12.
- Reports are bounded JSON from completed jobs. Existing historical exports
  retain their bounded CSV processing. Responses from the execution API are
  marked no-store. Artifact readers remain read-only.
- Local HTTP assumes a trusted workstation and same-user processes. It has
  no multi-user authentication, authorization, TLS, tenant isolation or
  deployment monitoring. Shared or public operation requires its own review.
