# Test completion report

**Project:** Online Leave Management System
**Assessment date:** 29 November 2026
**Recommendation:** **HOLD release** until high-risk defects are closed and branch protection is complete.

## Results

| Area | Actual result | Evidence |
|---|---|---|
| White-box coverage | 99.4% statements (671/675), 100% branches (120/120). The team reports a post-DEF-006-merge run with the same totals. | `evidence/reports/coverage.xml`, screenshot 51; see line-attribution note in `docs/COVERAGE_JUSTIFICATION.md`. |
| API | 5/5 operations, 11/11 documented status codes observed, 50/50 generated cases executed. | `docs/API_TEST_REPORT.md`, `evidence/reports/api_coverage.json`. |
| Mutation | 278/315 generic mutants killed (88.3%); 9/9 custom operators killed. | `docs/MUTATION_REPORT.md`, screenshots A05–A07. |
| Performance | Four 70-second `/balance/` runs at 1 and 5 VUs; p95 14.27–96.24 ms; 0% unexpected failures. | `docs/PERFORMANCE_REPORT.md`, raw summaries B05–B08. |
| Accessibility | Apply screen after fix: Lighthouse 100 and axe 0; other screens retain findings. | `docs/ACCESSIBILITY_REPORT.md`, axe/Lighthouse evidence. |
| Security | Six role/access checks passed; dependency audit clean after updates. Open findings remain, including approve/cancel on GET, insecure settings, CSP/SRI, and deployment hardening. | `docs/SECURITY_ASSESSMENT.md`, issue snapshot. |
| CI | Four workflow jobs exist with green-run evidence. Branch protection capture shows only one required check. | `docs/CI_REPORT.md`, screenshots A08. |
| Defects | Snapshot contains 16 open issues: 3 critical, 10 major, 3 minor. DEF-006 fix is merged; DEF-016 fix is present, but both issues remain open in the snapshot. | `evidence/reports/issues_snapshot.json`, `docs/DEFECT_ANALYSIS.md`. |

## Exit-criteria decision

- **EC1 functional:** Not met. Open high-risk defects include DEF-001, DEF-002, DEF-004, DEF-007, and DEF-009. DEF-006 is fixed in code/tests but the issue remains open.
- **EC2 coverage:** Branch target met; statement result is 99.4%, below the 100% target. The XML's line-level attribution predates the DEF-006 fix; the team reports the post-merge run kept the aggregate result, but its line report is absent.
- **EC3 security/access:** Not met. DEF-005 still records approve/cancel state changes on GET.
- **EC4 performance:** Met for the tested read-only `/balance/` operation and recorded local 1-/5-VU workloads only.
- **EC5 accessibility:** Partial. Apply screen meets the recorded target; remaining screens have findings.
- **EC6 mutation:** Met against the 80% threshold (88.3%, and all custom operators killed).

## DEF-011 triage and residual risk

DEF-011 is confirmed, minor severity and low priority, and remains open. Decision: retain as a low-priority product decision; the product owner should either add the views as supported routes with access tests or remove the unused views/templates. Direct-call tests do not make the functionality reachable.

The release blockers are invalid date/balance validation, rejection reason validation, admin approval parity, overlap bypass, state changes on GET, and incomplete branch protection. Security and accessibility findings also remain.

**Decision: Hold release.** Close or formally disposition high-risk defects, add the post-merge coverage line report, finish accessibility remediation, and require all four CI checks in branch protection before release approval.
