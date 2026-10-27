param([string]$Tectonic)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
if (-not $Tectonic) {
    $localCompiler = Join-Path $taskRoot '.venv/Scripts/tectonic.exe'
    if (Test-Path -LiteralPath $localCompiler) { $Tectonic = $localCompiler }
    elseif (Get-Command tectonic -ErrorAction SilentlyContinue) { $Tectonic = (Get-Command tectonic).Source }
    else { throw 'Informe -Tectonic com o caminho do executável oficial. Consulte o README.' }
}
$Tectonic = (Resolve-Path -LiteralPath $Tectonic).Path
Push-Location $taskRoot
try {
    New-Item -ItemType Directory -Path 'output','tmp/report' -Force | Out-Null
    & $Tectonic --keep-logs --outdir tmp/report reports/pre_projeto.tex
    if ($LASTEXITCODE -ne 0) { throw 'Falha de compilação LaTeX; consulte o log.' }
    $destination = 'output/pre_projeto.pdf'
    try { Copy-Item -LiteralPath 'tmp/report/pre_projeto.pdf' -Destination $destination -Force }
    catch [System.IO.IOException] {
        $destination = 'output/pre_projeto_revisado.pdf'
        Copy-Item -LiteralPath 'tmp/report/pre_projeto.pdf' -Destination $destination -Force
    }
    Move-Item -LiteralPath 'tmp/report/pre_projeto.log' -Destination 'tmp/pre_projeto.log' -Force
    Write-Output "Relatório: $destination"
} finally { Pop-Location }
