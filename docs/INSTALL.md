# Install and look after Evasight

[START_HERE.md](../START_HERE.md) has the short version. Each person runs Evasight on their own
computer. It has no logins, so do not share a running copy over a network.

In the commands below, use `python3.13` on a Mac and `py -3.13` or `python` on Windows.

## Two ways to get the project

- **Complete copy (zip).** Has the code, the web page and the 21 data and model files. Nothing else is needed.
- **Git copy.** Has only the code. Also install Node.js, and give a folder that has the data files, such
  as a complete copy or a backup:

  `python run_evasight.py install --data-from "FOLDER"`

## Commands

| Command | What it does |
|---|---|
| `run_evasight.py install` | Sets up everything. Safe to repeat |
| `run_evasight.py start` | Starts Evasight. Add `--port 8766` if the port is in use |
| `run_evasight.py check` | Checks the files and repeats the self-check |
| `run_evasight.py share FILE.zip` | Makes a complete copy for another person. Needs a Git copy |

On Windows, `start_evasight.ps1` also still works.

## The self-check

The models were qualified on one Windows computer. Other processors can round numbers differently,
so on a Mac each feature stays locked until the self-check reproduces the recorded results there.
It runs during installation, and again with `check`. Repeat it after changing Python or a package.

## Share

`share` includes the committed code, the web page and the data files. It leaves out Git history,
unfinished changes and other research files. **Check the dataset licences before you pass it on.**

## Back up and repair

The Python of Evasight is `.venv\Scripts\python.exe` on Windows and `.venv/bin/python` on a Mac.

1. Back up the data and models: `<that Python> -m application.app_data backup "FOLDER"`
2. Find damaged files: `run_evasight.py check`
3. Rename a file reported as "different". Nothing overwrites it for you. Then run
   `run_evasight.py install --data-from "FOLDER"`
4. If packages are damaged, rename `.venv` and install again.

## Go back to an earlier version (Git copy)

Commit or copy your own changes and stop Evasight. Run `git switch --detach <commit>`, then start
Evasight. Return with `git switch <branch>`.
