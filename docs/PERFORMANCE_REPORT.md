# Performance and Recovery Report

## Operation and limits defined before measurement

Operation: authenticated `GET /balance/` using the synthetic `emp1` account. Login happens once in k6 `setup()` and the same session cookie is reused for measured requests. The operation is read-only, queries one `LeaveBalance` plus five recent leave applications, and renders one local HTML page.

Targets for both 1-VU and 5-VU workloads:

- p95 response time at most 500 ms.
- Unexpected failure rate below 1%, where an unexpected failure is a network error, a response other than HTTP 200, or a response that does not contain the expected Leave Balance content.

Justification recorded before testing: on the same local machine with no internet dependency, a simple read-only employee page should normally complete well below half a second. A 500 ms p95 allows for this older test laptop, Django template rendering, and SQLite variability without accepting visibly slow interaction. Fewer than 1% unexpected failures allows occasional measurement noise but rejects a workload that is functionally unreliable. These match provisional EC4 in `docs/EXIT_CRITERIA.md`.

## Workload design

Script: `tests/team/performance/balance_load.js`. Runner: `scripts/run_k6.ps1`.

- Executor: `constant-vus`.
- Full-load duration: 70 seconds for every run (more than the required 60 seconds).
- Workloads: 1 VU twice, then 5 VUs twice.
- Same build and machine for all four runs.
- `reset_db.ps1` recreates, migrates, and seeds the SQLite database before every run.
- Django starts with `runserver 127.0.0.1:8000 --noreload` for each run and is stopped afterward.
- The k6 summary is saved under `evidence/reports/performance/` for every run.

## Environment

| Item | Measured value |
|---|---|
| Machine | HP ProBook 4540s |
| CPU | Intel Core i5-3210M @ 2.50 GHz; 4 logical processors |
| RAM | 8,074 MB |
| OS | Windows 11 Pro 10.0.22000, build 22000 |
| Python | 3.14.6 |
| Django | 5.2.17 |
| Database | SQLite (`db.sqlite3`) |
| k6 | 2.4.0 |

## Load-test results

Results remain blank until each raw summary and student screenshot are verified.

| Run | VUs | Full load | p95 (ms) | Requests/s | Unexpected failures | p95 target | Failure target | Evidence |
|---|---:|---:|---:|---:|---:|---|---|---|
| 1-VU run 1 | 1 | 70 s | 14.27 | 99.58 | 0.00% | Pass | Pass | B05; `k6_1vu_run1.json` |
| 1-VU run 2 | 1 | 70 s | 22.45 | 70.22 | 0.00% | Pass | Pass | B06; `k6_1vu_run2.json` |
| 5-VU run 1 | 5 | 70 s | 94.03 | 84.53 | 0.00% | Pass | Pass | B07; `k6_5vu_run1.json` |
| 5-VU run 2 | 5 | 70 s | 96.24 | 85.81 | 0.00% | Pass | Pass | B08; `k6_5vu_run2.json` |

Run 1 interpretation: both targets passed with wide margins. All 14,112 checks passed across setup and 7,055 completed balance iterations. k6 reported one interrupted iteration when the fixed 70-second scenario stopped; it was not a completed unexpected response and did not affect the 0% check/failure result.

Run 2 interpretation: both targets again passed, with 10,006 successful checks and 5,002 completed balance iterations. Its p95 was 8.18 ms higher and throughput was 29.36 requests/s lower than run 1 despite the controlled build, workload, and starting data. This repeatability difference is reported as machine/runtime variability on the older shared test host; it does not change the target result.

Five-VU run 1 interpretation: all 12,010 checks passed across setup and 6,004 completed balance iterations. p95 increased to 94.03 ms under concurrency, about 4.2 to 6.6 times the two 1-VU p95 values, while remaining 405.97 ms below the limit. Throughput fell below 1-VU run 1 but exceeded 1-VU run 2, consistent with CPU/template-rendering contention and the variability already observed. No SQLite error appeared because this chosen operation performs reads rather than concurrent writes.

Five-VU run 2 interpretation: all 12,214 checks passed across setup and 6,106 completed iterations. Its p95 was 96.24 ms and throughput 85.81 requests/s, within 2.21 ms and 1.28 requests/s of the first 5-VU run. This is much more repeatable than the 1-VU pair. Both targets passed in all four runs. The 5-VU p95 increase shows contention, but the chosen read-only operation did not reproduce SQLite write-lock trouble; that result must not be generalized to write-heavy operations.

Overall comparison: actual p95 ranged from 14.27 to 96.24 ms, always below 500 ms. Unexpected failures were 0% in every run. EC4 therefore passes for this operation and these two workloads on the recorded local environment. Maximum individual durations exceeded one second in several runs, so p95 passing does not mean every request was fast; tail outliers remain a residual observation.

## Recovery test

Operation: approve a pending three-day annual leave. Test: `tests/team/performance/test_recovery.py::test_approval_failure_rolls_back_and_retry_applies_once`.

The test double uses `unittest.mock.patch` to make `LeaveApplication.save()` raise a controlled `RuntimeError` on the application write during approval. The real test database and earlier balance write remain active, so persisted state can be inspected after the simulated dependency failure. The patch then ends, restoring the real dependency, and the same approval is retried.

Correct expected lifecycle:

- Initial: Pending, annual balance 20, zero approval notifications.
- After failed application write: still Pending, balance still 20, zero notifications.
- After restored dependency and one retry: Approved, balance 17, one notification.

Observed before correction:

- After failure: Pending, balance 17, zero notifications.
- After retry: Approved, balance 14, one notification.

Cause: `admin_approve_leave` saves the reduced `LeaveBalance` before saving the approved `LeaveApplication`, with no enclosing database transaction. The first failure leaves the earlier write committed. The retry sees a still-Pending application and deducts again. This violates PR1 and is tracked as DEF-016. The correct-behaviour test is strict xfail in the normal suite; `--runxfail` exposes the real assertion failure for B09.

Correction: `admin_approve_leave` now uses `transaction.atomic()` around the locked application row, locked balance row, balance save, application save, and notification creation. Email remains outside the database transaction. The test's strict xfail marker was removed after GitHub issue #19 recorded DEF-016. Approval and rejection timestamps now use Django's timezone-aware `timezone.now()`.

Verification after correction: the controlled failure is rolled back to Pending/balance 20/no notification; after restoring the real save method, one retry produces Approved/balance 17/one notification. The focused recovery test passes without warnings. The final verified suite reports 235 passed and 28 intentional xfails; Django system and migration checks are clean. B10 is the student-captured passing evidence.
