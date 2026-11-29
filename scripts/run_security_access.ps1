$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot 'venv\Scripts\python.exe'

if (-not (Test-Path -LiteralPath $python)) {
    throw 'Project virtual environment not found. Run: python -m venv venv; pip install -r requirements-dev.txt'
}

if (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue) {
    throw 'Port 8000 is already in use. Stop that server before running the security evidence tests.'
}

$server = $null
$testExitCode = 1

try {
    $server = Start-Process `
        -FilePath $python `
        -ArgumentList 'scripts/e2e_server.py' `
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
        throw 'The local Django test server did not become ready within 60 seconds.'
    }

    $env:PW_REUSE_SERVER = '1'
    & npx.cmd playwright test tests/team/e2e/security_access.spec.js --project=chromium
    $testExitCode = $LASTEXITCODE
}
finally {
    Remove-Item Env:\PW_REUSE_SERVER -ErrorAction SilentlyContinue

    $listener = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        Stop-Process -Id $listener.OwningProcess -Force -ErrorAction SilentlyContinue
    }
    if ($server -and -not $server.HasExited) {
        Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
    }
}

exit $testExitCode
