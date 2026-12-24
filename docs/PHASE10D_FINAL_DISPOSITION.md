# Phase 10D final disposition and proposed scope-limited closure

Phase 10D scientific acceptance remains open. The proposal is to close
the Phase 10D investigation and documentation milestone with the
audited feasibility results and temporary collaboration checkpoint,
subject to explicit approval. Sharath is pausing development for a few
days while Likhith continues, after which Sharath will resume. Both
remain active collaborators and share all remaining responsibilities.
This checkpoint does not transfer ownership or exclusive responsibility.
The original research criteria continue to govern any later benchmark
or detector claim.

| Acceptance requirement | Result |
| --- | --- |
| Preserve the approved Phase 10A safeguards and Phase 10B/C CIC-IDS2017 release | Existing application implementation and release evidence preserved. Both qualified bindings and all seven viewer artifacts verified. |
| Authoritative prospective intake | V2 is authoritative. The legacy CLI refuses prospective intake. Coverage includes unknown root, evidence-binding and prior-use fields, whitespace in prior-use identifiers, and duplicate JSON keys at both root and nested levels. Valid metadata remains provisional. |
| Traceable public-flow intake and bounded audit | Verified 15 complete v1 flow tables and READMEs, 44 durable backup payloads and three SQLite indexes. The expansion acquired 4,186,567,535 bytes of complete flow tables against the 6,000,000,000-byte authorization. Earlier retries are incompletely accounted for. |
| Minimum class support and independent groups | Nine captures meet 100 observations per class before attrition. Seven candidate contexts remain, or six under the conditional 34/60 device link. Zero of the required seven groups have verified independence. |
| Prior-use, leakage, power and sealed cohort freeze | Unmet. Exact-event overlap is zero under the audited key. Feature vectors repeat, device/session linkage is unresolved and no cohort-specific power or acceptance limits were established. No partitions were assigned. |
| Native classification, calibration and numerical parity | Gated by cohort eligibility. No model fit, thresholds, calibration, held-out metrics or native runtime results. |
| Separate native SHAP and LIME qualification | Gated by eligibility and model freeze. Native numerical checks, fidelity, rank stability, coverage and performance measures are unavailable. |
| Prospective review screening | Gated. No held-out comparison with the locked non-explanation comparator, incremental recall interval, abstention or latency estimate. |
| Historical classification-disagreement diagnostic | Completed as secondary descriptive evidence. The exposed cache had 878 disagreements in 274,132 observations. At 1% review, raw margin found 515, calibrated margin 232 and fixed random 12. |
| Operational evasion endpoint and promotion | Unmet. No qualifying adjudicated cohort, independently verified same-context controls, frozen protocol amendment, capture-held-out evaluation or promotional evidence. |

## Grouping and supported population

The audit treats each publisher v1 scenario as an initial capture unit.
Keep fragments with their original scenario if a later export splits
files. Combine captures 34/35 and 48/49 pending independent collection
records because each pair shares a day and reported gateway. Group
across exact event dependencies if present. The full audit found none.
Treat the 34/60 shared reported host address as a sensitivity case,
since the address establishes neither reuse nor independence of a
physical device. The provider describes the infected scenarios as
Raspberry Pi captures and documents the benign-only captures on other
device families. The publisher's scenario list and inspected READMEs
do not supply a device and session registry. [Publisher methods](https://www.stratosphereips.org/datasets-iot23).

The observed population is the selected IoT-23 v1 laboratory flow
tables under their published label rules. The intended narrower
benchmark concerns original flows within comparable mixed captures.
The audit supports feasibility counts, not an estimate of generalization
to unseen devices, other networks, or independently adjudicated evasion.
Benign-only devices are contextual evidence. Verify which features
contributed to labels before freezing a model feature contract.
[Expanded audit and group results](phase10d_expanded_benchmark_results.md).

## Public records reviewed for the operational endpoint

| Public record | Evidence available and missing |
| --- | --- |
| [IoT-23 v1 release](https://zenodo.org/records/4743746) and [publisher methods](https://www.stratosphereips.org/datasets-iot23) | Documented analyst-informed, rule-applied flow labels. The release does not identify independently adjudicated deliberate concealment events paired with verified same-context non-evasion controls. |
| [IoT-23 v2 provider notes](https://mcfp.felk.cvut.cz/publicDatasets/IoT-23-Dataset-v2/README.html) | Provider describes a work-in-progress revision of the original captures. A later export does not establish independence from v1 or furnish the operational outcome. |
| [UNB CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html) and [CSE-CIC-IDS2018 registry](https://registry.opendata.aws/cse-cic-ids2018/) | Scenario-derived intrusion benchmark releases. The public descriptions do not bind blinded evasion judgments to the exact original observations, monitoring context and matched controls required here. |
| [MACCDC archive description](https://www.netresec.com/?page=MACCDC) | Competition captures provide a defensive monitoring setting. The public index does not supply independently ruled-in, ruled-out and indeterminate event outcomes with an observation linkage and same-population controls. |

The search was limited to published documentation and prior local
provenance audits. A qualifying existing collection would need research
and aggregate-reporting permission, a documented monitoring configuration,
original inference-time observations, independently corroborated
concealment and monitoring outcomes, blinded adjudicators and a
disagreement process, comparable non-evasion controls, and stable
incident, session, capture and prior-use keys. A custodian would hold
final membership and outcomes until a development-supported power
analysis, review budget, acceptance limits and signed freeze are in
place. No qualifying collection was confirmed in the sources reviewed.
[Frozen operational protocol](phase10d_operational_validation_protocol.md).

## Decision requested after independent review

Approve scope-limited completion of the Phase 10D investigation and
documentation milestone, with operational and prospective native gates
recorded as open. Keep the existing localhost capability boundary and
historical evidence. Any later advancement requires the missing
independent evidence and the original quantitative acceptance gates.
Six shared subphases, 10E–10J, remain planned and are not started by this
disposition. Likhith's short continuation should use a separate branch
and shared progress record; Sharath will inspect and synchronize that
work on resumption. Neither the temporary pause nor this disposition
changes scientific thresholds or implies scientific acceptance.

## Final local verification

| Check | Result |
| --- | --- |
| Python application suite | 87 passed, four dependency deprecation warnings. |
| Frontend unit suite | Three passed. |
| Edge integration | Four passed, including qualified SHAP, qualified LIME and cancellation. A Node color-setting warning appeared. In that run LIME took 3.484 s and peaked at 1,360,695,296 bytes, and SHAP took 7.390 s and peaked at 1,426,112,512 bytes. These are guarded CIC-IDS2017 application measurements. |
| Ruff | Application and all Phase 10D scripts passed. A broader application/scripts scan reported one baseline C419 in unchanged `scripts/check_ready.py:61`. |
| ESLint, standalone TypeScript and production build | Passed. |
| Git whitespace | Tracked diff and complete patch checked. Windows line-ending notices appeared. |
| Research integrity and release bindings | Passed. Verified 78 checkpoint payloads, 44 durable files, eight prior review archives with 263 listed payloads, nine model inputs, seven viewer artifacts and the qualified SHAP/LIME bindings. Reproduced aggregate grouping without repeating the flow audit. |

The complete historical research-workflow regression remains a Phase
10G deliverable. Independent review and all publication actions are
pending.
