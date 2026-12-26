# Sets up Evasight in this folder: Python environment, web packages and verified data files.
param(
    [string]$DataFrom,
    [string]$Python
)

$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $check = 'import struct, sys; sys.exit(not (sys.version_info[:2] == (3, 13) and struct.calcsize(''P'') == 8 and sys.platform == ''win32''))'
    if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) { throw 'Install Node.js 22 or later first.' }

    $own = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $own -PathType Leaf)) {
        $candidates = if ($Python) { @($Python) } else {
            @(Get-Command python.exe -All -ErrorAction SilentlyContinue | ForEach-Object { $_.Source }) +
            @((Join-Path $env:LOCALAPPDATA 'Programs\Python\Python313\python.exe'), (Join-Path $env:USERPROFILE 'anaconda3\python.exe'))
        }
        $base = $null
        foreach ($item in $candidates) {
            # The WindowsApps entries only open the Store.
            if ($item -like '*\WindowsApps\*' -or -not (Test-Path -LiteralPath $item -PathType Leaf)) { continue }
            # Skip the Python of another project's environment, which could be deleted later.
            & $item -c 'import sys; sys.exit(sys.prefix != sys.base_prefix)'
            if ($LASTEXITCODE -ne 0) { continue }
            & $item -c $check
            if ($LASTEXITCODE -eq 0) { $base = $item; break }
        }
        if (-not $base) { throw 'Install 64-bit Python 3.13, or give its path with -Python.' }
        Write-Host "1/4 Creating the Python environment with $base"
        & $base -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Could not create the Python environment.' }
    }
    & $own -c $check
    if ($LASTEXITCODE -ne 0) { throw 'The .venv folder does not use 64-bit Python 3.13. Rename it and run this again.' }

    Write-Host '2/4 Installing Python packages (about 1.6 GB on disk)'
    & $own -m pip install --quiet --disable-pip-version-check 'pip==26.3.1'
    if ($LASTEXITCODE -ne 0) { throw 'Could not update pip.' }
    & $own -m pip install --quiet --no-deps --require-hashes -r application/requirements-lock.txt
    if ($LASTEXITCODE -ne 0) { throw 'Python package installation failed.' }
    & $own -m pip check
    if ($LASTEXITCODE -ne 0) { throw 'Installed Python packages do not fit together.' }

    Write-Host '3/4 Installing web packages'
    & npm.cmd --prefix application/web ci --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw 'Web package installation failed.' }

    Write-Host '4/4 Checking data and model files'
    [string[]]$action = if ($DataFrom) { @('copy', $DataFrom) } else { @('check') }
    & $own -B -m application.app_data @action
    if ($LASTEXITCODE -ne 0) { throw 'Data files are incomplete. Run again with -DataFrom and an Evasight or backup folder.' }

    & (Join-Path $PSScriptRoot 'start_evasight.ps1') -CheckOnly
    Write-Host 'Installation complete. Start Evasight with .\start_evasight.ps1'
} finally {
    Pop-Location
}
