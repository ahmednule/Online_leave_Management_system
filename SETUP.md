# Project Setup (Leave Management System)

## Upstream reference
- Upstream repository: https://github.com/ahmednule/Online_leave_Management_system
- Licence: MIT
- Baseline commit: e64e3bc51b58c8cfc4f07105189b63121bb7f438
- Baseline tag: baseline-e64e3bc (the untouched upstream state; restore with `git checkout baseline-e64e3bc`)
- Our fork: https://github.com/momnakhan24/Online_leave_Management_system
- Commits dated 2024 and earlier than the baseline tag belong to the upstream author (ahmednule), not to our team.

## Tool versions
| Tool | Version | Used for |
|------|---------|----------|
| Windows | 11 | development and evidence runs |
| Python | 3.12.0 (CI uses 3.12; performance runs on a second machine used 3.14.6) | application and tests |
| Django | 5.2.17 | application (pinned in requirements.txt) |
| Pillow / sqlparse / django-jazzmin | 13.0.0 / 0.6.0 / 3.0.0 | application (pinned in requirements.txt) |
| SQLite | bundled with Python | database |
| pytest / pytest-django | 9.2.0 / 4.14.0 | unit, API and recovery tests |
| coverage.py | 7.17.5 | statement and branch coverage |
| requests / PyYAML | 2.34.2 / 6.0.4 | API tests, OpenAPI generator |
| pip-audit, matplotlib | see `requirements-freeze.txt` | dependency audit, Pareto chart |
| Node.js / npm | v24.21.0 / 11.19.0 locally; Node 20 in CI | Playwright |
| Playwright (Chromium) | 1.65.1 | browser tests |
| @axe-core/playwright | ^4.14.1 (package.json; exact version in package-lock.json) | accessibility scan |
| Google Lighthouse | 13.5.0 | accessibility, best practices, SEO |
| Docker | 29.8.0 | SonarQube server and scanner |
| SonarQube | Community Build v26.11.0.134175 (image `sonarqube:community`) | static analysis |
| mutmut | 3.9.0 (Ubuntu 24.04 on WSL2, Python 3.12.3) | mutation testing |
| OWASP ZAP Desktop | 2.17.0 (Safe mode, passive only) | passive security scan |
| Grafana k6 OSS | 2.4.0 | load runs |
| Git | 2.52.0 | version control |

`requirements-freeze.txt` is the exact output of `pip freeze` from the environment that produced the evidence.

## Install
Run in PowerShell from the folder where you want the project:
```
git clone https://github.com/momnakhan24/Online_leave_Management_system.git
cd Online_leave_Management_system
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
npm ci
npx playwright install chromium
```
- `requirements-dev.txt` includes `requirements.txt` plus the test tools (pytest, pytest-django, coverage, PyYAML, requests, pip-audit, matplotlib).
- If Chromium cannot be downloaded, use an installed Chrome with `$env:PW_CHANNEL="chrome"`.
- Check the environment: `pip check`, `python manage.py check`, `python manage.py makemigrations --check --dry-run`.

## Seed test data and reset
`reset_db.ps1` deletes db.sqlite3, runs the migrations, then runs scripts/seed_data.py.
Run it to start from a known state and before every manual, k6 or browser run:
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

## Run the tests
| Purpose | Command |
|---------|---------|
| All unit, API and recovery tests | `pytest -q -W ignore` (expected: 235 passed, 28 xfailed) |
| Coverage | `coverage run -m pytest -q -W ignore` then `coverage report` and `coverage xml -o evidence/reports/coverage.xml` |
| Browser tests | stop anything on port 8000, then `npx playwright test` (it starts its own server from a clean database; never run it together with the dev server) |
| Regenerate API test data | `python scripts/generate_api_data.py` (see docs/API_TEST_REPORT.md) |
| Pareto chart | `python scripts/pareto.py` |

xfailed tests fail on purpose: each one points to an open defect logged in GitHub Issues.

## Static analysis (SonarQube)
1. Start the server: `docker run -d --name sonarqube -p 9000:9000 sonarqube:community`, then open http://localhost:9000 and create a token.
2. Create `evidence/reports/coverage.xml` with the coverage commands above.
3. From the repository root run the scanner image with the token (project settings are in `sonar-project.properties`):
```
docker run --rm --network host -e SONAR_HOST_URL=http://localhost:9000 -e SONAR_TOKEN=<token> -v "${PWD}:/usr/src" sonarsource/sonar-scanner-cli
```
In CI the same analysis runs in the `sonar` job of `.github/workflows/quality-gate.yml`.

## Mutation testing (mutmut)
mutmut 3 needs `fork`, so it runs in Ubuntu on WSL2 on a disposable copy of the repository. Steps and the exact `mutmut run` command are in docs/MUTATION_REPORT.md section 2. In short: copy the repository to WSL, `python scripts/prep_mutation.py`, `mutmut run` on the four business-rule views, `mutmut export-cicd-stats`, `python scripts/check_mutation.py 80`. Custom business-rule operators run on Windows with `python scripts\custom_mutants.py`.

## Accessibility
Lighthouse ran from Chrome DevTools while logged in as emp1 or admin1. Axe-core runs inside the Playwright usability tests. Reports are in evidence/reports/lighthouse and evidence/reports/axe.

## Security
- Passive ZAP scan: start ZAP Desktop in Safe mode so it listens on 127.0.0.1:8080, then run `.\scripts\run_zap_passive.ps1`. It routes the Playwright workflow tests through ZAP and does not spider or attack.
- Role checks: `.\scripts\run_security_access.ps1`.
- Dependency audit: `pip-audit -r requirements.txt`.

## Performance
Install k6 (`winget install k6`; the scripts expect `C:\Program Files\k6\k6.exe`), stop anything on port 8000, then run `.\scripts\run_k6.ps1 -VUs 1 -Run 1` (also `-VUs 1 -Run 2`, `-VUs 5 -Run 1`, `-VUs 5 -Run 2`). Each run resets the database, starts the server with `--noreload` and saves raw output in evidence/reports/performance. The recovery test is `pytest tests/team/performance/test_recovery.py`.

## CI
`.github/workflows/quality-gate.yml` runs four jobs on every pull request: `tests`, `e2e`, `mutation` and `sonar`. Documentation: docs/CI_REPORT.md.

## Notes
- db.sqlite3 and __pycache__ are not tracked. The upstream database contained real-looking accounts, so we replaced it with synthetic data.
- Use only synthetic data. The security and performance checks are run on your own local copy.