# Project Setup (Leave Management System)

## Upstream reference
- Upstream repository: https://github.com/ahmednule/Online_leave_Management_system
- Licence: MIT
- Baseline commit: e64e3bc51b58c8cfc4f07105189b63121bb7f438
- Baseline tag: baseline-e64e3bc (untouched upstream state)
- Our fork: https://github.com/momnakhan24/Online_leave_Management_system

Commits dated before the baseline tag belong to the upstream project rather than this team.

## Environment and principal tools

- Windows 11; Python 3.12 in CI (the recorded performance machine used Python 3.14.6); SQLite.
- Django 5.2.17, Pillow 13.0.0, sqlparse 0.6.0 and django-jazzmin 3.0.0.
- pytest/pytest-django and coverage.py; Playwright with Chromium and axe-core.
- SonarQube Community Build in Docker; mutmut; OWASP ZAP 2.17.0; pip-audit; Lighthouse; k6 2.4.0.
- Git 2.52 and Node v24 locally; CI uses Node 20.

Exact Python application pins are in `requirements.txt`; development Python tools are in `requirements-dev.txt`; JavaScript versions are locked by `package-lock.json`.

## Install
```
git clone https://github.com/momnakhan24/Online_leave_Management_system.git
cd Online_leave_Management_system
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
npm ci
npx playwright install chromium
```

Verify the environment with:

```powershell
python -m pip check
python manage.py check
python manage.py makemigrations --check --dry-run
```

## Seed test data and reset
`reset_db.ps1` deletes db.sqlite3, runs the migrations, then runs scripts/seed_data.py.
Run it to start from a known state and before every test run:
```
.\reset_db.ps1
```

## Start the application
```
python manage.py runserver
```
Open http://127.0.0.1:8000/

## Synthetic test accounts (created by the seed script)
| Username | Role     | Password   |
|----------|----------|------------|
| emp1     | Employee | Test@12345 |
| emp2     | Employee | Test@12345 |
| admin1   | Admin    | Test@12345 |

Leave types: Annual Leave, Sick Leave, Other Leave.
New employees start with a balance of 20 annual, 10 sick and 5 other days.

## Run the automated checks

| Purpose | Command |
|---|---|
| Unit, API and recovery suite | `python -m pytest -q -W ignore` (current result: 235 passed, 28 xfailed) |
| Coverage | `python -m coverage run --branch -m pytest -q -W ignore`; `python -m coverage report -m`; `python -m coverage xml -o evidence/reports/coverage.xml` |
| Browser/use-case/accessibility tests | `npx playwright test` |
| Security access decisions | `.\scripts\run_security_access.ps1` |
| Dependency audit | `python -m pip_audit -r requirements.txt` |
| API-data regeneration | `python scripts\generate_api_data.py` |
| Recovery test | `python -m pytest tests\team\performance\test_recovery.py -q` |

The Playwright configuration starts its own clean server. Stop a manually started development server on port 8000 before running Playwright.

## Specialized tools

- SonarQube: the reproducible CI setup and thresholds are in `.github/workflows/quality-gate.yml`; local settings are in `sonar-project.properties`.
- Mutation: follow the exact mutmut preparation/run commands in `docs/MUTATION_REPORT.md`; run custom operators with `python scripts\custom_mutants.py`.
- ZAP: start ZAP Desktop in Safe mode on `127.0.0.1:8080`, then run `.\scripts\run_zap_passive.ps1`. Do not use an active scan.
- k6: run `.\scripts\run_k6.ps1 -VUs 1 -Run 1`, repeat for run 2, then repeat both runs with `-VUs 5`. Each run resets data and saves raw output.
- Lighthouse: run through Chrome DevTools while signed in with the relevant synthetic account; axe runs in Playwright.

## Notes
- db.sqlite3 and __pycache__ are not tracked. The upstream database contained real-looking accounts, so we replaced it with synthetic data.
- Inspect the original upstream state with `git show baseline-e64e3bc:<path>` or create a separate branch/worktree from the tag; do not overwrite submission work.
