# Risk Register

Scoring: Likelihood (L) 1-5 x Impact (I) 1-5 = Score.
Levels: Low 1-5, Medium 6-11, High 12-19, Critical 20-25.
Higher level means more techniques and deeper coverage (see Approach column).
Evidence: D = defect already logged, T = confirmed by running the app, S = from source review. The residual-risk table records the state after testing on 29 November 2026.

## Product risks

| ID | Risk | L | I | Score | Level | Approach (technique and depth) | Evidence / links |
|----|------|---|---|-------|-------|--------------------------------|------------------|
| PR1 | Leave balance becomes wrong: deduction is clamped at 0 instead of refusing, approval paths may differ, or a partial failure may commit/double-apply a deduction | 4 | 5 | 20 | Critical | Unit: full MCC and MC/DC on the balance rule. API: BVA on duration vs balance. Read back the balance after every success and rejection. Controlled failure/retry test and atomic transaction for multi-record transitions. Mutation testing on this module. | DEF-002, DEF-007, DEF-016, T, S |
| PR2 | Invalid dates accepted (end before start, very long ranges) | 5 | 4 | 20 | Critical | BVA with 3 points on every date limit, EP on date groups. Unit and API levels. | DEF-001, DEF-002, T |
| PR4 | Overlap rule can be bypassed (checks only the new start date, and only Pending applications) | 4 | 4 | 16 | High | Decision table of all condition combinations, MC/DC, API test with repeated requests. | S, FR3, BR2 |
| PR6 | State-changing actions work on GET (approve, cancel), so a link can change data (CSRF-style risk) | 4 | 4 | 16 | High | Security checks in Playwright and API tests. ZAP passive scan. Source review of method checks. | T (approve), S (cancel) |
| PR8 | Insecure configuration: DEBUG on, secret key committed, old dependencies | 4 | 4 | 16 | High | pip-audit, ZAP passive scan, settings review. | S |
| PR7 | Application rejected with an empty reason | 5 | 3 | 15 | High | Decision table (reason present or blank), EP, unit and API tests. | DEF-004, BR4 |
| PR5 | A normal employee performs admin actions or sees other users' data | 3 | 5 | 15 | High | Access matrix, Playwright role checks (one allowed and one denied per action), API tests with the wrong role. | FR5, FR6 |
| PR3 | Unexpected input causes a server error (500) instead of a clear message | 4 | 3 | 12 | High | EP with one invalid value per test, API negative tests, error handling review. | DEF-003, T |
| PR9 | Screens are hard to use with a keyboard or screen reader | 3 | 3 | 9 | Medium | Lighthouse and axe-core on both key screens, one keyboard navigation test. | Accessibility report: keyboard flows U1/U2 passed; apply screen after-fix Lighthouse 100 and axe 0; other screens retain axe findings. See `docs/ACCESSIBILITY_REPORT.md`. |

## Project risks

| ID | Risk | L | I | Score | Level | Mitigation |
|----|------|---|---|-------|-------|------------|
| PJ1 | Unstable internet interrupts pushes, installs and Docker downloads (seen during this project) | 4 | 3 | 12 | High | Commit locally often and push when the connection is stable. Download Docker images early. |
| PJ2 | Teammates are new to the tools or unavailable, so areas slip behind schedule | 3 | 4 | 12 | High | Weekly progress report. Each member owns one area from the start. Shared documents are started early. |

## Residual risk after testing

| ID | Original | Evidence and current condition | Open defects | Residual | Disposition |
|----|----------|--------------------------------|--------------|----------|-------------|
| PR1 | Critical | DEF-016 rollback/retry is fixed. Over-balance leave and Django-admin approval parity remain wrong. | DEF-002, DEF-007 | High | Release blocker; retain automated regression and centralize approval logic. |
| PR2 | Critical | EP and 3-point BVA confirm reversed dates and over-balance leave are accepted. | DEF-001, DEF-002 | High | Release blocker; add server-side validation and rerun BVA. |
| PR3 | High | Registration failure was fixed, but malformed dates and missing profile template still produce errors. | DEF-003, DEF-008 | Medium | Fix before general release; negative tests remain xfail. |
| PR4 | High | Pending overlap cases pass, but approved and partial overlaps bypass the rule. | DEF-009 | High | Release blocker; correct interval/status logic and rerun decision table. |
| PR5 | High | Six automated access decisions passed across employee/admin roles. | None | Low | Accepted for tested actions; keep access tests in CI. |
| PR6 | High | Approve and cancel still change state on a plain GET request. | DEF-005 | High | Release blocker; require POST plus CSRF and rerun access tests. |
| PR7 | High | Empty rejection reason is accepted. | DEF-004 | High | Release blocker; validate non-empty reason. |
| PR8 | High | Dependency advisories were fixed, but secret/DEBUG, CSP, SRI and response-hardening findings remain. | DEF-010, DEF-012, DEF-013, DEF-014 | High | Release blocker for production deployment; harden configuration and assets. |
| PR9 | Medium | Keyboard checks passed and apply screen is fixed to Lighthouse 100/axe 0; other screens retain documented findings. | Accessibility findings | Medium | Accept only for the assessed fixed-screen criterion; remediate remaining screens later. |
| PJ1 | High | Local commits allowed progress during unstable internet; remote operations still depend on connectivity. | N/A | Medium | Commit locally, retain installers/caches, and push during stable periods. |
| PJ2 | High | All areas have evidence, but documentation inconsistencies and incomplete personal records required late correction. | N/A | Medium | Owners must review their areas and rehearse reruns before submission/viva. |
