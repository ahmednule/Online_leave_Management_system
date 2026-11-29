param(
    [Parameter(Mandatory = $true)]
    [ValidateSet(1, 5)]
    [int]$VUs,

    [Parameter(Mandatory = $true)]
    [ValidateSet(1, 2)]
    [int]$Run
)

$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot 'venv\Scripts\python.exe'
$k6 = 'C:\Program Files\k6\k6.exe'
$resultDirectory = Join-Path $projectRoot 'evidence\reports\performance'
$resultFile = Join-Path $resultDirectory "k6_${VUs}vu_run${Run}.json"

if (-not (Test-Path -LiteralPath $python)) {
    throw 'Project virtual environment not found.'
}
if (-not (Test-Path -LiteralPath $k6)) {
    throw 'k6 was not found at C:\Program Files\k6\k6.exe.'
}
if (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue) {
    throw 'Port 8000 is already in use. Stop that server before starting a measured run.'
}

New-Item -ItemType Directory -Path $resultDirectory -Force | Out-Null
Set-Location -LiteralPath $projectRoot

Write-Host "Resetting the SQLite database for ${VUs} VU run ${Run}..."
& (Join-Path $projectRoot 'reset_db.ps1')

$server = $null
$testExitCode = 1

try {
    $server = Start-Process `
        -FilePath $python `
        -ArgumentList 'manage.py', 'runserver', '127.0.0.1:8000', '--noreload' `
        -WorkingDirectory $projectRoot `
        -WindowStyle Hidden `
        -PassThru

    $ready = $false
    for ($attempt = 0; $attempt -lt 120; $attempt++) {
        try {
            $response = Invoke-WebRequest -Uri 'http://127.0.0.1:8000/accounts/login/' -UseBasicParsing -TimeoutSec 1
            if ($response.StatusCode -eq 200) {
                $ready = $true
                break
            }
        }
        catch {
            Start-Sleep -Milliseconds 500
        }
    }

    if (-not $ready) {
        throw 'The Django server did not become ready within 60 seconds.'
    }

    Write-Host "Starting measured ${VUs} VU run ${Run}: 70 seconds at constant load."
    & $k6 run `
        --env "BASE_URL=http://127.0.0.1:8000" `
        --env "VUS=$VUs" `
        --env 'DURATION=70s' `
        --summary-export $resultFile `
        tests/team/performance/balance_load.js
    $testExitCode = $LASTEXITCODE
}
finally {
    $listener = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        Stop-Process -Id $listener.OwningProcess -Force -ErrorAction SilentlyContinue
    }
    if ($server -and -not $server.HasExited) {
        Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "Raw summary: $resultFile"
exit $testExitCode
