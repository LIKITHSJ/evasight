# Phase 10I: installation and local operation

**Status, 26 December 2026:** accepted by Sharath with the limits below, including that no Mac has been
tried yet. Independent review by Likhith is still open.

Each person runs Evasight on their own computer (see [Phase 10H](PHASE10H.md)). Public hosting, HTTPS, DNS and online
monitoring were not built. They are **deferred, not met**. The guide is [INSTALL.md](INSTALL.md).

## What was tested

A new folder was cloned from Git and installed from nothing with
`install_evasight.ps1`, since replaced by `run_evasight.py` (see below).

| Check | Result |
|---|---|
| Install time, fast connection | About one minute |
| Python packages | 63, all checked by SHA-256. All 25,368 installed files equal the qualified setup |
| Data and model files | 21 of 21 verified |
| Tests in the new folder | 371 Python and 15 Edge tests passed, 2 skipped |
| Start with the normal launcher | 5 seconds |
| 240 page and data requests, 4 at once | All answered, 95% within 0.14 seconds |
| 240 page and data requests, 12 at once | All answered, 95% within 0.58 seconds |
| Damaged model and missing evidence file | Reported by the check, prediction refused |
| Restore from backup | Recovered, and the damaged file was not overwritten |
| Back to the Phase 10G version and forward again | Both started correctly |

The two skipped tests need raw research files that the application does not use.

## Problems found and fixed

- The installer first chose the Python of the old project folder. It now skips other projects'
  environments.
- Running the installer again without a data folder failed.
- One research test failed instead of skipping when its raw data was absent.
- Phase 10H asked for a newer `pip`. New installations use 26.3.1, which had no known advisories.

## Limits

- Tested on the same computer, using its existing Python and Node.js. A second computer has not
  been tried.
- **No Mac has been tried yet.** See below.
- Intel Macs are not supported, because PyTorch 2.15 has no version for them.
- The data files are not in Git. A complete copy includes them, subject to the dataset licences.

## Mac support and complete copies, added the same day

Sharath asked for Mac support for a colleague, and for anyone with the project files to be able to run it.

| Change | Detail |
|---|---|
| One installer for both systems | `run_evasight.py` with `install`, `start`, `check` and `share` |
| Exact Mac packages | The lock file has the same 63 versions for Apple Silicon, by SHA-256. All their stated requirements are met |
| Time and memory limits outside Windows | The worker is watched and stopped at the same 30 seconds and 2 GiB |
| Self-check | Outside Windows, each feature unlocks only after it reproduces the recorded results. Limits were set before the first run |
| Complete copies | One zip with code, web page and data. It runs without Node.js |

No Mac was available. The code for systems other than Windows was tested on Ubuntu, from a complete
copy without Node.js. Only the package installation differed: Ubuntu packages were installed by hand,
with two package labels adjusted, because Ubuntu is not a supported system.

- All nine self-checks passed. Scores and explanation weights differed from the recorded ones by at most 4e-9.
- Predictions, SHAP and LIME worked, and Ctrl+C closed everything.
- 377 Python tests passed and 7 were skipped, in three runs.
- One bug was found and fixed: a worker could inherit the memory reading of its parent and be stopped wrongly.

**Still open:** a colleague installs a complete copy on a Mac and sends back the nine self-check lines.
