# Coverage justification

Target: 100% statement and branch coverage of server-side business logic.

Verified on 29 November 2026 with `coverage run --branch -m pytest -q -W ignore` followed by `coverage report -m`:

- 235 passed and 28 expected failures.
- 683 of 683 statements covered (100%).
- 120 of 120 branches covered (100%), with no partial branches.

The current machine-readable result is `evidence/reports/coverage.xml`. The earlier screenshot `evidence/screenshots/51_coverage_final_99_statement_100_branch.png` is retained as historical evidence from before DEF-006 was fixed.

## Lines not covered

None. Earlier measurements reported 99.4% because four lines at the end of `register()` were never reached: DEF-006 returned a 500 response after creating the account. Pull request #21 fixed the duplicate profile/balance creation, its strict-xfail test now passes, and those lines are covered.

## Direct-call coverage

`admin_analytics` and `manage_leave_types` have no URL route. `tests/team/test_direct_views.py` covers their current implementation with `RequestFactory`. DEF-011 remains open so the product owner can either add supported routes and access tests or remove the unused views/templates.

## Expected failures are not coverage gaps

The 28 xfailed tests point to known open defects. Their code paths execute and count toward coverage; their assertions intentionally expose incorrect behaviour. The traceability matrix and GitHub issues identify each defect.

## Measurement scope

`.coveragerc` excludes migrations, scripts, the virtual environment, `node_modules`, `manage.py`, ASGI/WSGI entry points, `users/tests.py`, and the test suite. These are generated, bootstrap, tooling, or test code rather than server-side business logic.
