# Weekly Progress Report: week 01

Period: 21/11/2026 to 26/11/2026. This is the historical week-one snapshot; counts below describe that period, not the final project totals.

## Work recorded

- Fork, baseline tag, setup and reset scripts, and synthetic seed data.
- Test basis, initial risk register (9 product and 2 project risks), exit criteria, traceability, and test plan.
- 101 automated tests: 89 passing, 12 expected failures associated with known defects.
- 8 defect issues logged by the end of the period.
- Statement coverage increased from the reported 47% baseline to 93.6% during the week.

Static analysis, API tests and generator, Playwright, security, performance, mutation, and CI were listed as not started at the end of this period. Later results are in the reports linked from `docs/TEST_COMPLETION_REPORT.md`.

## Control actions recorded

| Problem | Action |
|---|---|
| Test file saved in the wrong folder, causing fewer collected tests | Check the collection count and folder listing after adding each test file. |
| Coverage below the 100% target | Work in risk-based batches, starting with lifecycle and admin paths. |
| Unrouted views not reachable through the test client | Record and directly test unrouted code; retain DEF-011 for product triage. |
| Internet interruptions | Commit locally and retry remote operations when stable. |
| SonarQube setup delayed | Continue test management and unit-test work while setup is completed. |

## Week-one GQM snapshot

| Question | Metric | Value during week one | Interpretation at the time |
|---|---|---:|---|
| Defect density | Defects / thousand statements | 8 / 0.675 = 11.9 | Early snapshot; two defects linked to Critical risks. |
| Requirements tested | Requirements with a test / total | 10/10 = 100% | FR3 was only partly covered then. |
| Code exercised | Statement coverage | 93.6% | Early snapshot; final run reached 100% statement and branch coverage. |
| Fixes holding | Reopened / fixed | 0/0 | Not measurable then. |

Final status and GQM values are in `docs/progress/status-snapshot.md`. Genuine actual hours still need to be entered in the test plan by the members who performed the work; the audit does not fabricate them.
