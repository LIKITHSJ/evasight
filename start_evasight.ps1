param(
    [ValidateRange(1024, 65535)][int]$Port = 8765,
    [switch]$CheckOnly
)

$ErrorActionPreference = 'Stop'
$previousPath = $env:PYTHONPATH
Push-Location -LiteralPath $PSScriptRoot
try {
    if ($env:EVASIGHT_PYTHON) {
        $python = $env:EVASIGHT_PYTHON
        if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
            throw 'EVASIGHT_PYTHON does not point to a Python executable.'
        }
    } else {
        # This workspace first, then the environment of the original workspace beside it.
        $python = @(
            (Join-Path $PSScriptRoot '.venv\Scripts\python.exe'),
            (Join-Path (Split-Path $PSScriptRoot -Parent) 'evasight-ml-research\.venv\Scripts\python.exe')
        ) | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
        if (-not $python) {
            throw 'No Python environment found. Create .venv and install application/requirements.txt.'
        }
    }
    Write-Host "Using Python: $python"
    & $python -B -c 'import fastapi, uvicorn, numpy'
    if ($LASTEXITCODE -ne 0) { throw 'Install application/requirements.txt in the Python environment.' }
    # Prediction workers inherit this path. Without it they cannot import the project package.
    $source = Join-Path $PSScriptRoot 'src'
    $env:PYTHONPATH = if ($previousPath) { "$source;$previousPath" } else { $source }
    & $python -B -c 'import os, sys, evasight; sys.exit(not os.path.samefile(os.path.dirname(evasight.__file__), os.path.join(sys.argv[1], ''evasight'')))' $source
    if ($LASTEXITCODE -ne 0) { throw 'The evasight package in src could not be loaded from this workspace.' }
    if ($CheckOnly) {
        Write-Host 'Environment check passed.'
        return
    }
    if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
        throw 'Node.js and npm are required to build the frontend.'
    }
    if (-not (Test-Path -LiteralPath 'application/web/node_modules/.bin/tsc.cmd')) {
        throw 'Run npm.cmd --prefix application/web ci.'
    }
    & npm.cmd --prefix application/web run build
    if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed.' }
    & $python -B -m application.phase8_preflight
    if ($LASTEXITCODE -ne 0) { throw 'Application preflight failed.' }
    Write-Host "Evasight is starting at http://127.0.0.1:$Port. Press Ctrl+C to stop."
    & $python -B -m uvicorn application.server:app --host 127.0.0.1 --port $Port --limit-concurrency 16
    if ($LASTEXITCODE -ne 0) { throw "Backend exited with code $LASTEXITCODE." }
} finally {
    $env:PYTHONPATH = $previousPath
    Pop-Location
}
