# Final monitoring snapshot

Date: 29 November 2026. Week 01 remains a historical progress report; this file records the final measured state.

| Metric/area | Final state | Interpretation/control action |
|---|---|---|
| Automated suite | 235 passed, 28 expected failures | Each xfail maps to a known open defect; keep strict markers until verified fixes merge. |
| Coverage | 683/683 statements and 120/120 branches (100% each) | EC2 passes; regenerate `coverage.xml` whenever source/tests change. |
| Requirements | FR1–FR10 all traced to executed tests (10/10, 100%) | Behavioural correctness still fails on requirements linked to open defects. |
| Defects | 16 discovered; 13 open and 3 fixed/closed | Open: 2 critical, 8 major, 3 minor. Prioritize EC1/EC3 blockers. |
| Reopen rate | 0 reopened / 3 closed = 0% | Continue regression coverage for DEF-006, DEF-015 and DEF-016. |
| API generation | 50/50 generated cases, 5/5 operations, 11/11 statuses | Retain the generator/spec path for the viva change task. |
| Mutation | 88.3% generic, 9/9 custom | Above the 80% gate; survivors are classified in the mutation report. |
| CI | `tests`, `e2e`, `mutation`, and `sonar` pass and are documented as required | A09 records the failing-to-passing fix PR. |
| Performance | Four runs pass; p95 14.27–96.24 ms; 0% failures | Result applies only to `/balance/` at 1/5 VUs. |
| Security | Six access checks pass; dependency audit clean; five security defects remain open | Keep release on HOLD pending GET/configuration hardening. |

Final release recommendation remains **HOLD**. Planned-versus-actual effort cannot be completed automatically; genuine member-recorded hours must be entered in `docs/TEST_PLAN.md` before the final PDF is produced.
