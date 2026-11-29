# This PowerShell script runs automated browser tests against a local Django server while routing all network traffic through OWASP ZAP to passively record security evidence.

# Specifically, it performs four steps:

# Validates the environment: Checks that the Python virtual environment exists, ZAP is running on port 8080, and port 8000 is free.

# Starts the local server: Launches the Django test server (e2e_server.py) on port 8000 and waits until the login page responds.

# Executes Playwright tests through ZAP: Runs three leave-management end-to-end tests (uc1, uc3, uc4) using ZAP (127.0.0.1:8080) as an HTTP proxy so ZAP can passively inspect the authenticated traffic and check for security issues.

# Cleans up: Resets the proxy environment variables and shuts down the background Django server once the tests finish.
$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot 'venv\Scripts\python.exe'

if (-not (Test-Path -LiteralPath $python)) {
    throw 'Project virtual environment not found. Run: python -m venv venv; pip install -r requirements-dev.txt'
}

if (-not (Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue)) {
    throw 'ZAP is not listening on port 8080. Start ZAP Desktop in Safe mode before running this script.'
}

if (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue) {
    throw 'Port 8000 is already in use. Stop that server before running the ZAP evidence tests.'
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
    $env:PW_PROXY = 'http://127.0.0.1:8080'
    & npx.cmd playwright test `
        tests/team/e2e/uc1_apply_leave.spec.js `
        tests/team/e2e/uc3_approve_leave.spec.js `
        tests/team/e2e/uc4_reject_leave.spec.js `
        --project=chromium
    $testExitCode = $LASTEXITCODE
}
finally {
    Remove-Item Env:\PW_REUSE_SERVER -ErrorAction SilentlyContinue
    Remove-Item Env:\PW_PROXY -ErrorAction SilentlyContinue

    $listener = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        Stop-Process -Id $listener.OwningProcess -Force -ErrorAction SilentlyContinue
    }
    if ($server -and -not $server.HasExited) {
        Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
    }
}

exit $testExitCode
