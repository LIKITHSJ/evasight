# Run Evasight

Works on 64-bit Windows and on Macs with an Apple chip (M1 or newer). Intel Macs are not supported.

## 1. Install these first

| | Windows | Mac |
|---|---|---|
| [Python 3.13](https://www.python.org/downloads/) | Needed | Needed |
| `libomp`, with [Homebrew](https://brew.sh): `brew install libomp` | Not needed | Needed |
| [Node.js](https://nodejs.org/) 22 or later | Only with a Git copy | Only with a Git copy |

## 2. Install Evasight, once

Unzip the folder. Open PowerShell (Windows) or Terminal (Mac), go into the folder and run:

| Windows | Mac |
|---|---|
| `py -3.13 run_evasight.py install` | `python3.13 run_evasight.py install` |

This needs internet and about 2 GB of space. It ends with a self-check: nine lines that should all say PASS.
A feature that says FAIL stays locked, and everything else works.

## 3. Start it

| Windows | Mac |
|---|---|
| `py -3.13 run_evasight.py start` | `python3.13 run_evasight.py start` |

Open http://127.0.0.1:8765 in your browser. Press Ctrl+C in the same window to stop.

If `py` is not found on Windows, use `python`. More help: [docs/INSTALL.md](docs/INSTALL.md).
