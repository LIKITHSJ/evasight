# Phase 10I: installation and local operation

**Status, 26 December 2026:** ready for Sharath's acceptance. Independent review by Likhith is still to come.

Evasight stays on one computer (see [Phase 10H](PHASE10H.md)). Public hosting, HTTPS, DNS and online
monitoring were not built. They are **deferred, not met**. The guide is [INSTALL.md](INSTALL.md).

## What was tested

A new folder was cloned from Git and installed from nothing with `install_evasight.ps1`.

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
- Predictions need Windows. On a Mac or Linux they stay locked.
- The data files are not in Git and must be passed on separately, subject to the dataset licences.
