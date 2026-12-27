# Phase 10C anchor-weighted empirical LIME follow-up

The original expanded empirical configuration passed 10/12 independent
checks. Its two failures were anchor errors on one test original despite
held-out R² above 0.89. That cohort was excluded from the follow-up
qualification and its outcomes did not enter development. The original
development, freeze and qualification artifacts were retained.

## Anchor influence on development originals

The unit-weight anchor contributed 0.081–0.423% of total fitting weight
(median 0.138%), with total mass 237–1,238 and 8,192 non-anchor fits per
run. The failing development original had positive signed intercept
errors of 0.25545 and 0.21601, and held-out R² of 0.92917 and 0.92890.
Its median fit distances were 6.283 and 6.275 in the standardized
coordinates. Minimum distances were 3.390 and 0.218, so measured local
support differed across seeds even though both intercepts overshot.

The unit-weight fits had median effective sample size 2,146, design
rank 39–68 out of 79, median regularized condition number 68,708 and
median held-out output variance 0.02750. The variance range was
1.43e-11–0.1832. With a 25% anchor weight, median fit ESS fell to 15.93
and median condition number rose to 79,386. Design rank and held-out
weights were unchanged. The development maximum anchor error fell
from 0.25545 to 0.01566 and median held-out R² moved by less than 0.0005.
This controlled comparison shows that the anchor's influence in the
objective mattered. It does not identify the independent effects of
feature dependence, sparse immediate support or model nonlinearity.

## Candidate comparison

| Anchor fitting weight | Distinct passes | Median held-out R² | Median anchor error | Median rank |
| --- | ---: | ---: | ---: | ---: |
| Historical unit weight | 10/12 | .85690 | .004913 | .9414 |
| 0.5% | 10/12 | .85689 | .004774 | .9421 |
| 2% | 10/12 | .85681 | .004537 | .9307 |
| 8% | 11/12 | .85664 | .003087 | .9238 |
| 25% | 12/12 | .85649 | .001568 | .9252 |

Every candidate produced six defined rank comparisons and six exact
replays. The selected 25% policy passed 12/12 again on six untouched
validation originals, with median held-out R² 0.84393, median anchor
error 0.00181 and median rank 0.94671.

## Qualification and scope

The frozen method passed 12/12 distinct checks on the fresh,
label-stratified test cohort. Minimum held-out weighted R² was 0.55250
and median was 0.85674. Maximum anchor error was 0.02556 and median was
0.00726. All six replay comparisons were exact, all six rank comparisons
were defined with median Spearman 0.94928, and there were zero incomplete
or numerical records. The qualification measurement phase took 2.22 s
with process peak working set 1,372,459,008 bytes.

The method fits all features using LimeBase and an SVD ridge regressor
with a free intercept. The anchor appears once. Its increased weight is
part of the loss. Anchor agreement is in-sample and held-out fidelity
measures generalization to disjoint, locality-weighted original training
rows. Signed coefficients describe slopes in scaled feature coordinates.
The conclusion is specific to this empirical reference, model and
neighborhood definition. It does not establish standard tabular LIME
qualification, effects of interventions or operational detector validity.

[Protocol](phase10c_followup_v1_protocol.md) ·
[Development](audit/phase10c_followup_v1_development.json) ·
[Confirmation](audit/phase10c_followup_v1_confirmation.json) ·
[Freeze](audit/phase10c_followup_v1_freeze.json) ·
[Qualification](audit/phase10c_followup_v1_qualification.json)


## Final independent approval

The reviewer verified 53 payload checksums and the 31-file patch
round-trip, independently checked arithmetic for 126 recorded calls,
passed 24 qualification and integrity checks, and confirmed all 12
original Phase 10C artifacts were preserved byte for byte. These checks
reviewed the local results and implementation. The local research
runner produced the development, confirmation and qualification calls.
The earlier 10/12 qualification remains in the original report.
[Closure record and archive hash](phase10_acceptance.md).
