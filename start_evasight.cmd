@echo off
powershell.exe -NoProfile -File "%~dp0start_evasight.ps1"
if errorlevel 1 pause
