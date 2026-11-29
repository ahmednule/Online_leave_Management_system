$ErrorActionPreference = 'Stop'

$projectRoot = $PSScriptRoot
$python = Join-Path $projectRoot 'venv\Scripts\python.exe'
$database = Join-Path $projectRoot 'db.sqlite3'

if (-not (Test-Path -LiteralPath $python)) {
    throw 'Project virtual environment not found. Run: python -m venv venv; pip install -r requirements-dev.txt'
}

Set-Location -LiteralPath $projectRoot
if (Test-Path -LiteralPath $database) {
    Remove-Item -LiteralPath $database
}
& $python manage.py migrate --noinput
& $python scripts\seed_data.py
