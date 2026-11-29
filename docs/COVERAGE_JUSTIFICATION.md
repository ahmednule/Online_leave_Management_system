# Coverage justification

## Verified result

The team reports a manually run coverage result of **99.4% statement coverage and 100% branch coverage**. The checked-in machine-readable report at `evidence/reports/coverage.xml` also records 671/675 statements (99.41%) and 120/120 branches (100%). This matches the recorded white-box screenshot `evidence/Screenshots/51_coverage_final_99_statement_100_branch.png`.

## Uncovered-line attribution

The checked-in XML marks `users/views.py` lines 484–487 uncovered. That line-level report predates the merged DEF-006 registration fix; the fix and its now-passing test were merged afterward. The team reports the post-merge coverage run retained the same aggregate percentages. Therefore the old four-line attribution does not describe the current source and is not presented as the current coverage gap. The post-merge line-level report is not included in this repository snapshot; only its aggregate result is recorded here.

## Unrouted views

`admin_analytics` and `manage_leave_types` have no URL route in `leave_management_system/urls.py` or `users/urls.py`. `tests/team/test_direct_views.py` exercises the functions directly. DEF-011 is confirmed, minor severity and low priority, and remains open. Triage decision: retain as a low-priority product decision; the product owner can either add supported routes with access tests or remove the unused views/templates.

## Measurement scope

`.coveragerc` excludes migrations, scripts, the virtual environment, `node_modules`, `manage.py`, ASGI/WSGI entry points, `users/tests.py`, and `tests/`. The result describes the configured Python application scope.
