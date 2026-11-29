# Coverage justification

Target: 100% statement and branch coverage of server-side business logic.
Achieved: 100% statement (683 of 683) and 100% branch (120 of 120), measured on 29 November 2026 with `coverage run -m pytest -q -W ignore` followed by `coverage report` (235 passed, 28 expected failures).

## Lines not covered

None. Earlier measurements reported 99.4% because four lines at the end of `register()` in users/views.py (profile save, login, success message, redirect) were never reached: the view returned a 500 error after creating the account (DEF-006). The fix was merged in pull request #21, the strict-xfail test then passed, and those lines are now executed.

## Covered by direct-call tests (not reachable by URL)

`admin_analytics` and `manage_leave_types` (users/views.py) are not routed by leave_management_system/urls.py or users/urls.py, so the test client cannot reach them. They are tested in tests/team/test_direct_views.py by building a request with RequestFactory and calling the view function directly. This is also reported as a dead-code finding (DEF-011).

## Expected failures are not coverage gaps

The 28 xfailed tests each point to an open defect. The code those tests run is executed (so it counts as covered); what fails is the assertion about correct behaviour. They are listed in docs/TRACEABILITY.md and GitHub Issues.

## Excluded by configuration

Migrations, asgi.py, wsgi.py, manage.py, users/tests.py, the tests folder, scripts, venv and node_modules are omitted in .coveragerc. They are boilerplate, tooling or test code with no business logic. Sonar excludes the same boilerplate in sonar-project.properties (`sonar.coverage.exclusions`).