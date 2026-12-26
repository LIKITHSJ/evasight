# Phase 10H: security for local use

**Status, 26 December 2026:** accepted by Sharath with the limits below. Independent review by
Likhith is still open.

## Scope decision

Sharath chose to run Evasight on one computer, for its own user. It is not a shared or public
service, so logins, user accounts, usage quotas and HTTPS were deliberately not built. The roadmap
planned this phase for a shared service. Those requirements are **deferred, not met**.

**Before anyone else can use a running copy over a network,** build and review: logins and session
ending, private jobs and results per user, usage limits, HTTPS, secret storage, an activity log,
and a check of the dataset licences. Other researchers can install their own copy instead.

## What is protected, and from whom

| Threat | Protection | Tested |
|---|---|---|
| Another computer connects | The launcher listens on 127.0.0.1 only. The application also refuses any other address with 403, however it was started | Yes, on every kind of route |
| A website open in the browser sends jobs or reads results | Changing requests need a local header and the same origin. No cross-origin access is granted | Yes |
| A website points its own name at this computer | Only known host names are accepted | Yes |
| Harmful input | Only listed models, registered records and three operations. Request bodies are limited to 1 KiB | Yes |
| Reading files outside the application | Documents and artifacts come from fixed lists | Yes |
| Changed model, data or evidence files | SHA-256 is checked before loading. A mismatch locks the capability | Yes |
| A job that uses too much time or memory | 30 seconds, 2 GiB, one job at a time | Yes |
| Private details in logs | Refusals log no address, header or query | Yes |

**Who can do what:** the person at this computer can use everything. Everyone else can use nothing.

## Not protected

- Other programs, or other people signed in to the same computer, can reach the application while
  it runs. A result can be read by anyone there who has its random ID, for 15 minutes.
- Someone who can edit the project folder can change the code and the checksums.
- A tunnelling or port-forwarding tool could carry outside visitors in as if they were local. Do not
  use one with Evasight.

## Library check

Run on 26 December 2026 with Sharath's approval. Only names and versions were sent, to PyPI and npm.

- **Web page:** 114 npm packages, no known vulnerabilities.
- **Python:** 64 packages, two with advisories. All others had none.
  - `pip` 25.1.1 has six advisories that apply when installing packages. It is not used while the
    application runs. Update it to 26.2 or later before the next installation (Phase 10I).
  - Pillow 13.0.0 has one, CVE-2026-137940, with no fixed version listed. It needs `ImageMath`, which neither
    the project nor its installed libraries use. Pillow is installed for another library.
- **Secrets:** a pattern search of the full Git history found no keys or tokens.

Advisories change. Repeat the check before a release.

## Changes in this phase

- Added the refusal of other computers and a header that stops other sites embedding responses.
- Removed read access for a development page on port 5173, which nothing uses.
- Added `application/tests/test_phase10h.py`.

Checks: 369 Python and 15 Edge tests passed. The web page itself did not change.
