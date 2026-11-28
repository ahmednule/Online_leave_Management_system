@'
# Coverage justification

Target: 100% statement and branch coverage of server-side logic.
Achieved: 99.4% statement (671 of 675), 100% branch (120 of 120), measured on 29 November 2026 with `coverage run --branch -m pytest -q -W ignore` (204 passed, 29 expected failures).

## Lines not covered

| File / lines | Reason not covered | Evidence | Risk |
|---|---|---|---|
| users/views.py 484-487 | The last four lines of register() (balance creation, login, success message, redirect). The view returns a 500 error after the account is created (DEF-006), so execution never reaches them. | Issue DEF-006; strict xfail test test_register_creates_account_and_logs_in in tests/team/test_pages_and_admin.py | Covered automatically when DEF-006 is fixed. The strict xfail test will then report an unexpected pass, which tells us to remove the marker. |

## Covered by direct-call tests (not reachable by URL)

admin_analytics and manage_leave_types (users/views.py) are not routed by leave_management_system/urls.py or users/urls.py, so the test client cannot reach them. They are tested in tests/team/test_direct_views.py by building a request with RequestFactory and calling the view function directly. This is also reported as a dead-code finding (DEF-011).

## Excluded by configuration

Migrations, asgi.py, wsgi.py, users/tests.py and the tests folder are omitted in .coveragerc. They are boilerplate or test code with no business logic.
'@ | Set-Content -Encoding ascii docs\COVERAGE_JUSTIFICATION.md
