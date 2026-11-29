# Test completion report

**Project:** Online Leave Management System

**Assessment date:** 29 November 2026

**Recommendation:** **HOLD release** because EC1 and EC3 are not met.

## Tested and results

| Area | Current result | Evidence |
|---|---|---|
| White-box | 235 passed, 28 expected failures; 683/683 statements and 120/120 branches (100% each). | `docs/COVERAGE_JUSTIFICATION.md`, current `coverage.xml` |
| API/integration | 5/5 operations, 11/11 documented status codes and 50/50 generated cases executed. | `docs/API_TEST_REPORT.md`, `api_coverage.json` |
| Use cases | All six use cases and documented flows automated in Playwright, with screen and persisted-state assertions. | `docs/USE_CASES.md`, Playwright suite/report |
| Mutation | 278/315 generic mutants killed (88.3%); 9/9 custom operators killed. | `docs/MUTATION_REPORT.md`, A05–A07 |
| Accessibility | Apply screen improved to Lighthouse 100 and axe 0; remaining screens retain documented findings. | `docs/ACCESSIBILITY_REPORT.md`, reports 47–50 |
| Security | Six access decisions passed and dependency audit is clean; DEF-005/010/012/013/014 remain. | `docs/SECURITY_ASSESSMENT.md`, B01–B04 |
| Performance/recovery | Four 70-second runs passed (p95 14.27–96.24 ms, 0% failures); atomic rollback/retry test passes. | `docs/PERFORMANCE_REPORT.md`, B05–B10 |
| CI | PR #21 documents required checks failing then all four passing; PR #24 also completed all four checks. | `docs/CI_REPORT.md`, A09a/A09b |
| Defects | 16 discovered: 13 open and 3 fixed/closed. Open: 2 critical, 8 major, 3 minor. | GitHub Issues, `docs/DEFECT_ANALYSIS.md` |

## Not tested or limited

- The assessment used local synthetic data and the Django development environment, not a production deployment.
- Performance covers authenticated `GET /balance/` at 1 and 5 VUs, not write-heavy operations or larger workloads.
- ZAP was passive only; no active attack or production penetration test was performed.
- Accessibility automation does not replace testing with screen-reader users, and only the apply screen was remediated and rerun.
- Direct-call tests cover two unrouted views, but they do not prove those features are reachable through a supported route.

## Deviations

- Known defects are represented by strict expected failures so the suite remains executable while preserving evidence of incorrect behaviour.
- The historical issue snapshot and Pareto chart contain all 16 defects before closure; current live status is 13 open and 3 closed.
- The earlier 99.4% coverage screenshot is retained historically; the current verified measurement is 100% statement and branch coverage.

## Release criteria

| Criterion | Target | Actual | Decision |
|---|---|---|---|
| EC1 | All Critical/High business-rule tests pass; zero linked critical/major open defects | DEF-001/002/004/007/009 remain open | Fail |
| EC2 | 100% statements, 100% branches, 10/10 FRs traced | 100%, 100%, 10/10 | Pass |
| EC3 | All role checks pass; zero GET state changes | Six role checks pass; DEF-005 remains | Fail |

EC4, EC5 and EC6 pass within their defined scopes. Full actual-versus-target results are in `docs/EXIT_CRITERIA.md`.

## Open defects and residual risk

The release-blocking behaviours are invalid date/balance handling, empty rejection reason, admin approval parity, overlap bypass and state-changing GET requests. Production hardening also remains incomplete. `docs/RISK_REGISTER.md` gives a residual level and disposition for PR1–PR9 and PJ1–PJ2; it is the authoritative per-risk table.

DEF-011 remains a confirmed minor, low-priority product decision: add supported routes plus access tests or remove the unused views/templates.

**Decision: HOLD.** Do not approve release until EC1 and EC3 pass or the responsible product owner formally accepts and documents those risks. Submission of the academic evidence package may still proceed with an honest HOLD decision.
