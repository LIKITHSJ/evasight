# Install and look after Evasight

For one person on one Windows computer. Evasight has no logins, so do not share it over a network.

## You need

- 64-bit Windows 10 or 11
- [Python 3.13](https://www.python.org/downloads/), 64-bit
- [Node.js](https://nodejs.org/) 22 or later
- About 3 GB of free space
- The project folder, and the 21 data and model files (374 MB). They are not in Git. Copy them from
  another Evasight folder or a backup, and check that the dataset licences allow it.

## Install

In PowerShell, in the project folder, with the path of the folder that has the data files:

```powershell
powershell -NoProfile -File .\install_evasight.ps1 -DataFrom "D:\Evasight-backup"
```

It creates `.venv`, installs exact package versions, copies the data files and checks everything by
SHA-256. It never overwrites a different file. It is safe to run again, without `-DataFrom` once the
data files are in place.

## Start and stop

```powershell
.\start_evasight.ps1
```

Open http://127.0.0.1:8765. Press **Ctrl+C** in PowerShell to stop. Port already in use means that
another copy is running: stop it, or start with `-Port 8766`.

## Back up

```powershell
.\.venv\Scripts\python.exe -m application.app_data backup "D:\Evasight-backup"
```

This saves the application's data and models. It does not save code, papers or other research files.

## Repair

1. Find the problem: `.\.venv\Scripts\python.exe -m application.app_data check`
2. Rename a file reported as "different". Nothing overwrites it for you.
3. Restore: `.\.venv\Scripts\python.exe -m application.app_data copy "D:\Evasight-backup"`
4. If packages are damaged, rename `.venv` and run the installer again.

## Go back to an earlier version

Commit or copy your own changes first. Stop Evasight, then:

```powershell
git switch --detach <commit>
.\start_evasight.ps1
```

Return with `git switch <branch>`. Data files do not change between versions.
