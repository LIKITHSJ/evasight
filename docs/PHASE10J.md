# Phase 10J: final paper and release

**Status, 26 December 2026:** paper and release candidate prepared. Not accepted, not published.
Started with Sharath's approval on the same day.

## What was made

| Item | Where |
|---|---|
| Final paper, complete draft | [evasight_paper.md](../paper/evasight_paper.md), with PDF and Word copies beside it |
| IEEE conference layout of the same paper | `paper/evasight_paper_ieee.pdf` and `.docx`, made by `scripts/build_ieee.py` |
| Build and check script | `scripts/build_paper.py` |
| Detector scores, recomputed from verified files | [phase10j_detectors.json](audit/phase10j_detectors.json), `scripts/measure_paper_detectors.py` |
| Outputs of the Phase 10F rerun | `results/instability_replay/` (`fpr1`, `thr0.5`, and `tiesafe` for ties kept together) |
| Tests that the paper still matches the evidence | `tests/test_paper.py` |

`paper/manuscript.md` and the section files are unchanged. They remain the working record.

## What changed from the working draft

- The draft reported the 24-flow pilot as its main result and did not include Likhith's instability study
  (`paper/06_instability.md`), which answers the research question directly. The study is now the
  main result, and the pilot is a short case study.
- The answer is mostly negative and is stated that way: no clear gain from instability in any of the six
  UNSW-NB15 models. A gain of up to about 0.05 cannot be ruled out for XGBoost.
- The Phase 10F rerun and its rounding problem are reported.
- One result was added from the existing files. At the 1% threshold, the *size* of the SHAP values adds
  to the score for the XGBoost models. It is reported as an unplanned observation, not as a finding.
- On 27 December 2026 the MLP training description was corrected. Early stopping never triggered for the three
  UNSW-NB15 MLPs: they ran all 50 epochs. This is now listed as a limitation.
- Phase and pull-request history was left out. The application appears only where its checks support the paper.
- Older numbers with unresolved sources were not used: the 42-feature UNSW-NB15 results, the
  duplicate counts and the CIC-IDS2018 sampling fraction.

## Roadmap requirements

| Requirement | Status |
|---|---|
| Claims checked against the correct data | Met for all four tables and the 21 statements the script checks. Other statements were checked by reading |
| Tables and figures rebuilt from evidence | Met. Figure 2 needs the pilot observations, which are not in Git |
| Installation, restart, restore and rollback | Met for local use in [Phase 10I](PHASE10I.md). There is no public site |
| Citations final | All 14 checked online on 26 and 27 December 2026. Two points remain, see below |
| Author names, order and approval | **Open**, needs both authors in writing ([authorship.md](authorship.md)) |
| Independent scientific and operational review | **Open**, Likhith |
| Permission to publish | **Open**. Nothing was pushed, merged or published |

## Before submission

1. **Both authors:** agree names and order, read the paper, and approve it in writing.
2. **Likhith:** check that sections 5 and 6 describe the study correctly, including the size observation.
3. **Citations:** read [8] in full, because only its abstract could be opened. [9] is under review: check its title and
   status again just before submission. The wider literature search is not complete.
4. **Dataset licences:** check them before sharing data or models.
5. **Code licence:** the repository has none, so others have no stated right to reuse the code. Both authors choose one.
6. **Venue:** choose one, then apply its template and rules on length and AI assistance.

## Release and rollback

The release is the local application plus the paper. Make the copy with
`python run_evasight.py share FILE.zip`, which uses committed files only. To go back, keep the
previous zip, or use the previous commit in a Git copy. Data files are checked by SHA-256 on installation.

## Citation check, 26 December 2026

Titles, authors, venues, pages and DOIs were compared with Crossref, arXiv or the publisher page. All 12
works exist. Crossref lists no correction or retraction for the eight it covers.

| Reference | Result |
|---|---|
| [1], [2], [3], [6], [12] | Correct. An arXiv number was added to [2] |
| [4], [7] | Correct. DOIs added, and pages for [7] |
| [5] | Replaced the dataset web page, which could not be opened, by the 2015 paper that introduces the dataset |
| [8] | Volume, issue and article number corrected. Its abstract reports that drift is **useful**, so sections 2 and 9 now say so and explain how our question differs |
| [9] | The authors changed the title in their second release, now used here. `paper/02_related_work.md` still has the old one |
| [10] | Correct. The abstract supports what we say |
| [11] | Year corrected to 2021. The text supports the claim about the time-to-live features |

**Added 27 December 2026:** [13] ASNM and [14] DReLAB, two public datasets with deliberate evasion. Authors, titles,
volumes, pages and DOIs match Crossref. The paper says why neither fits.

Phase 10D is closed as search finished, goal not met. This phase makes no claim about detecting evasion in operation.
