param([ValidateRange(1024, 65535)][int]$Port = 8765)

$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $python = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
    if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
        throw 'Missing .venv. Create it and install application/requirements.txt.'
    }
    & $python -B -c 'import fastapi, uvicorn, numpy'
    if ($LASTEXITCODE -ne 0) { throw 'Install application/requirements.txt in .venv.' }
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
    Pop-Location
}
