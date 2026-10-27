param([int]$MaxRequests = 0, [switch]$ExportOnly)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
$previousPythonPath = $env:PYTHONPATH
try {
    $python = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
    if (Test-Path $python) {
        $env:PYTHONPATH = (Join-Path $PWD '.venv/Lib/site-packages')
        & $python -c 'import requests'
        if ($LASTEXITCODE -ne 0) { throw 'Instale Python 3.12 e requests no ambiente .venv.' }
    } else {
        $python = Join-Path $PWD '.venv/Scripts/python.exe'
    }
    $arguments = @('-m', 'scripts.collect_strava_segments')
    if ($ExportOnly) { $arguments += '--export-only' }
    elseif (-not $env:STRAVA_ACCESS_TOKEN) {
        $credential = Read-Host 'Token de acesso Strava' -AsSecureString
        $env:STRAVA_ACCESS_TOKEN = [System.Net.NetworkCredential]::new('', $credential).Password
    }
    if ($MaxRequests -gt 0) { $arguments += @('--max-requests', "$MaxRequests") }
    & $python @arguments
} finally {
    Remove-Item Env:\STRAVA_ACCESS_TOKEN -ErrorAction SilentlyContinue
    Remove-Variable credential -ErrorAction SilentlyContinue
    $env:PYTHONPATH = $previousPythonPath
    Pop-Location
}
