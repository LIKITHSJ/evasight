# Phase 10D native model feasibility result

Dropping the CIC-IDS2017 feature contract changes the leading candidate
to IoT-23 v2. The provider publishes capture-level provenance, Zeek
features, and expert flow labels independent of an Evasight model.
This makes it a plausible dedicated-model dataset. The provider marks
v2 as unfinished. Confirm the exact release and usage terms with the
custodian before acquiring flow files.
[IoT-23 v2 provider documentation](https://mcfp.felk.cvut.cz/publicDatasets/IoT-23-Dataset-v2/README.html).

The metadata audit found 28 capture files. All 20 malware-scenario
files list Raspberry Pi devices. The eight benign-scenario files cover
three device families with counts 1, 1 and 6. The six Somfy files come
from the same original benign scenario, so file splitting does not
create six independent device groups. There is zero device-family
overlap between the publisher's benign-only and malware scenario types.
This is a scenario-level association, not evidence that every flow in
a malware capture is malicious or that mixed captures lack both labels.
Even treating the three benign device families as distinct leaves at
most one benign-only family per partition in a three-way division.
A filename-level split would not establish device-independent review
performance. The metadata alone cannot qualify a narrower mixed-capture
Raspberry Pi study either. We need verified distinct devices and
sessions, usable flow-label support by independent group, and a
same-context control sample or an explicitly narrow approved estimand.
[Measured audit](audit/phase10d_native_iot23_metadata.json).

## Alternative dispositions

- Local CIC-IDS2017 partitions remain exposed and source day is
  confounded with malicious category. A differently trained model does
  not undo provenance and prior-use limitations. CSE-CIC-IDS2018 can use
  native features, but the local export is missing verified row-to-capture
  linkage. UNSW-NB15 has labeled native features and supplied partitions,
  with physical capture and session independence still unverified.
  [Earlier local provenance inventory](phase6_alternative_dataset_audit.md).
- CTU-13 uses capture-specific expert labels and therefore remains a
  plausible scoped botnet benchmark. Its background class is distinct
  from independently confirmed benign traffic. Scenario-level device and
  incident overlap and supported class counts need verification before
  binary failure-screening evaluation. [CTU-13 provider](https://www.stratosphereips.org/datasets-ctu13/).
- HIKARI-2021's Zeek feature contract is no longer a blocker for a native
  model. The published scenario-derived labels, capture linkage in the
  exact export, and independent group-level class support still require
  verification. LITNET-2020 likewise needs verified incident grouping
  and an independent split manifest. CESNET-TLS-Year22 labels services.
  [HIKARI-2021 study](https://www.mdpi.com/2076-3417/11/17/7868) /
  [LITNET-2020 study](https://www.mdpi.com/2079-9292/9/5/800) /
  [CESNET study](https://www.nature.com/articles/s41597-024-03927-4).
- UGR'16 adds multi-month native NetFlow with explicit time windows.
  Provider background traffic is not independently adjudicated benign,
  and a calendar division alone cannot verify incident isolation.
  Binarizing all background as negative would change the scientific
  endpoint. [UGR'16 provider](https://nesg.ugr.es/nesg-ugr16/index.php) /
  [Dataset documentation](https://fkie-cad.github.io/COMIDDS/content/datasets/ugr16/).

The external dependency is the IoT-23 custodian's version and research
permission confirmation, device and session linkage, class support and
independent label audit for original connections, and enough comparable
controls and untouched capture groups. No flow records were downloaded,
no final membership was assigned, and no model, calibrator, explanation
or review performance was measured. The prospective protocol is ready
for refinement when the requested intake evidence arrives. Prior
historical disagreement results and the CIC-IDS2017 release are intact.
[Protocol proposal](phase10d_native_model_protocol.md).
