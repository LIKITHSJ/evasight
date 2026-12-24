# Evasight 0.2.0-rc.1 local release candidate

| Capability | Release state |
| --- | --- |
| Nine Phase 7 evidence pages | Available with hash verification and missing-file states |
| Offline CIC-IDS2017 original classification | Qualified for the 32 registered test positions |
| Other checkpoint families | Metadata and research evidence only |
| On-demand SHAP and LIME | Experimental, with visible configuration and per-result quality gates |
| Retrospective stability | Available for verified records |
| Operational evasion detector | Unsupported by independent evidence |
| Shared or public deployment | Pending separate authentication and security review |

On Windows use the repository virtual environment and pinned runtime versions
recorded in the qualification JSON. Install application requirements and run
`npm.cmd --prefix application/web ci`. Start on `http://127.0.0.1:8765` with
`powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\start_evasight.ps1`.
The optional CMD launcher follows the machine's PowerShell policy and uses no
bypass switch. Ctrl+C stops the application. The startup preflight verifies
archived availability and prints the local prediction state. Confirm
`/api/health` after startup.

Obtain approved data and model snapshots through the research handoff.
The qualification registry lists fixed input hashes. Missing inputs leave
the application in viewer mode. Investigate a digest mismatch before using
the bundle, and preserve the historical files. See the
[reproduction protocol](phase8_execution_protocol.md) and
[security review](phase8_security_review.md). This RC has no public tag or deployment.

## Closure decision

Local application acceptance passed at the default port. Retain 0.2.0-rc.1
for collaborator review. Full historical regression and archive integrity
remain open. See the [closure audit](phase8_completion_report.md) and
[execution record](application_testing.md). Independent paired validation,
shared deployment qualification and manuscript submission remain pending.
