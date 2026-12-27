# Draft request for an institutional security data custodian

Subject: Existing labeled flow records for an independent prediction review study

We are evaluating whether explanation signals improve how a fixed
intrusion classifier prioritizes predictions for human review. We seek
an existing authorized research collection and can work in an approved
enclave. Please share a data dictionary and aggregate feasibility counts
first. Please keep final evaluation outcomes and sensitive records
within your access boundary.

For prediction review, we need independently established benign or
malicious labels for original flows. For a separate evasion study,
please tell us whether your existing incident records contain blinded
adjudication of confirmed, ruled-out or indeterminate evasion, with
controls from the same review population. We can work on prediction
review without the evasion annotations. We are requesting existing
records only.

| Required evidence | Requested delivery |
| --- | --- |
| Authority | Dataset owner, permitted research and compute environment, agreement ID, retention terms, and aggregate export rules |
| Identity and grouping | Pseudonymous flow, incident, session, capture and near-duplicate component keys that remain stable across archive versions |
| Label provenance | Source of the intrusion labels, adjudication rubric, reviewer independence, disagreement resolution and indeterminate counts. For evasion, an independent incident-level record kept within the enclave. |
| Model input compatibility | Ordered original-flow feature schema, units, directions, extraction window, extraction build and configuration, and a custodian-run feature parity fixture for the existing model where compatible |
| Independence | Capture dates and group structure, prior-use match or exclusion attestation, training/calibration/reference separation, and separately sealed development, validation and evaluation groups |
| Support | Aggregate positive, negative and indeterminate counts by capture and independent group. For prediction review, we would estimate disagreement prevalence on development data before final power analysis. |

Please confirm whether your team can split the data by independent
captures, keep final labels sealed until the evaluation design is
signed, and release only aggregate metrics and reproducibility
metadata. We will supply the manifest contract, feature order and
checkpoint digests through the approved channel.
