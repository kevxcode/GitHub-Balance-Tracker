$ErrorActionPreference = "Stop"

$repo = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repo

$python = "C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe"
if (-not (Test-Path -LiteralPath $python)) { $python = "python" }

$extraPaths = @("C:\Program Files\nodejs", "C:\Program Files\GitHub CLI") | Where-Object { Test-Path -LiteralPath $_ }
if ($extraPaths.Count -gt 0) {
    $env:PATH = ($extraPaths -join ";") + ";" + $env:PATH
}
$env:GIT_TERMINAL_PROMPT = "0"

$git = "C:\Users\User\AppData\Local\Temp\opencode\mingit\cmd\git.exe"
if (-not (Test-Path -LiteralPath $git)) { $git = "git" }

$pythonScript = Join-Path $PSScriptRoot "add_day.py"
$statusFile = [System.IO.Path]::GetTempFileName()
Remove-Item -LiteralPath $statusFile -Force
$env:GITHUB_OUTPUT = $statusFile

Write-Output "GitHub Balance Tracker: checking today's entry..."
$exitCode = 0
try {
    & $python $pythonScript
    $exitCode = $LASTEXITCODE
} finally {
    Remove-Item Env:GITHUB_OUTPUT -ErrorAction SilentlyContinue
}
if ($exitCode -ne 0) {
    if (Test-Path -LiteralPath $statusFile) { Remove-Item -LiteralPath $statusFile -Force }
    exit $exitCode
}

$changed = $false
$day = ""
if (Test-Path -LiteralPath $statusFile) {
    foreach ($line in Get-Content -LiteralPath $statusFile) {
        if ($line -match '^changed=(.*)$') { $changed = ($Matches[1].Trim() -eq 'true') }
        if ($line -match '^day=(.*)$') { $day = $Matches[1].Trim() }
    }
    Remove-Item -LiteralPath $statusFile -Force
}

if ($changed) {
    & $git add -- README.md assets data docs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $git diff --cached --quiet
    if ($LASTEXITCODE -ne 0) {
        if (-not $day) {
            $day = (& $python -c "import json; print(json.load(open('data/history.json', encoding='utf-8'))['days'][-1]['day'])") -join ""
            $day = $day.Trim()
        }
        & $git commit -m "Add Day $day entry"
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
}

$count = (& $git rev-list --count origin/main..HEAD) -join ""
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if ([int]$count.Trim() -gt 0) {
    & $git -c credential.helper= -c credential.helper="!gh auth git-credential" push origin main
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
exit 0
