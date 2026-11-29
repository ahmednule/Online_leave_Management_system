# Defect Analysis and Root Cause Report

Sources: GitHub issue snapshot in `evidence/reports/issues_snapshot.json`, `docs/API_TEST_REPORT.md`, `docs/ACCESSIBILITY_REPORT.md`, `docs/SECURITY_ASSESSMENT.md`, `docs/PERFORMANCE_REPORT.md`, source review, and automated test evidence.

## RCA 1: DEF-007 — Django admin approval does not deduct balance

Risk: PR1 (Critical). GitHub: [issue #7](https://github.com/momnakhan24/Online_leave_Management_system/issues/7). Status: open.

### Five Whys

1. **Why does an admin bulk approval leave the balance unchanged?** `LeaveApplicationAdmin.approve_selected()` changes the status and creates a notification but never reads or updates `LeaveBalance`.
2. **Why can an approval path omit a required shared-record update?** The Django admin action implements approval separately from `admin_approve_leave`, so the two paths contain different steps.
3. **Why is the same business transition implemented twice?** Approval behavior is embedded in UI/controller code instead of one domain service or model operation used by every entry point.
4. **Why did tests not prevent the paths from diverging?** Early approval tests exercised the custom `/leaves/admin/{id}/approve/` route; the admin bulk-action parity test was added later and exposed the mismatch as a strict xfail.
5. **Why was entry-point parity not required earlier?** The requirement states the approval outcome but the initial design/test review did not inventory every UI path capable of performing that transition or require them to share one implementation.

Root cause: duplicated, controller-level approval logic with no single transactional service and initially incomplete cross-entry-point tests.

### Fishbone analysis

| Category | Contributing cause |
|---|---|
| People | A developer can reasonably focus on the visible status change and overlook the less-visible shared balance record when copying approval behavior. |
| Process | Code review/test planning did not include a checklist of all entry points that perform each state transition. |
| Code | `approve_selected`, `response_change`, and the custom approval view contain separate implementations. The admin versions omit balance logic. |
| Tests | The custom route had balance assertions before equivalent admin-path assertions existed. DEF-007 now remains visible as a strict xfail. |
| Tools | No static rule detects semantically incomplete duplicated workflows; coverage alone can execute both functions without proving equivalent outcomes. |
| Requirements | FR7 defines the final balance but originally did not map every approval entry point to the same postconditions. |

Corrective action: move approval into one atomic service that validates Pending state, locks/updates the matching balance, updates the application, and creates the notification; call it from the custom view and both Django-admin actions. Remove DEF-007 xfail only when every path passes the same postcondition tests.

Preventive action: maintain an entry-point-to-postcondition matrix for each state transition; require contract tests that run identical shared-record assertions through every UI/API entry point; flag substantial duplicated workflow logic during review.

## RCA 2: DEF-016 — failed approval write causes double deduction on retry

Risk: PR1 (Critical). GitHub: [issue #19](https://github.com/momnakhan24/Online_leave_Management_system/issues/19). Status: fixed, verified, merged in PR #20, and closed.

### Five Whys

1. **Why is the balance 17 while the application remains Pending after a failed approval?** The view commits `LeaveBalance.save()` before `LeaveApplication.save()` raises.
2. **Why is the earlier balance write not undone?** The multi-record transition had no `transaction.atomic()` boundary.
3. **Why does one retry reduce the balance to 14?** The failed application write leaves status Pending, so the retry treats it as unprocessed and repeats the deduction against the already changed balance.
4. **Why could one logical approval leave contradictory records?** Balance, application, and notification changes were independent view-level writes rather than one atomic domain operation.
5. **Why was this absent from the earlier tests?** Happy-path and repeated-success tests existed, but no test double forced a dependency failure between the first and second writes.

Root cause: a multi-model state transition lacked a database transaction and a controlled mid-transition failure test.

### Fishbone analysis

| Category | Contributing cause |
|---|---|
| People | The implementation followed the normal success sequence and assumed each database write would complete. |
| Process | The review checklist did not require atomicity analysis for operations that update multiple persistent records. |
| Code | Balance save occurred before application save without `transaction.atomic()` or row locks. Pending status then allowed a retry. |
| Tests | Existing tests covered success and repeated approval, not failure between writes followed by recovery. |
| Tools | Normal pytest/coverage cannot create this failure unless a test double deliberately raises at the dependency boundary. |
| Requirements | The expected recovery invariant—after failure, no partial state change—was implicit until the performance/recovery activity made it explicit. |

Corrective action completed: wrap the locked application, locked balance, both saves, and notification creation in `transaction.atomic()`. Keep email outside the transaction. The correct-behavior test now verifies rollback and a single-effect retry; B09 shows the failure before correction and B10 shows the pass.

Preventive action: require a transaction and a controlled failure/retry test for every state transition that changes more than one persistent record; include persisted-state assertions after both failure and retry.

## Pareto analysis by GitHub `cat:` label

Generated by `scripts/pareto.py` from all live GitHub issues, with the source snapshot saved to `evidence/reports/issues_snapshot.json`.

| Rank | Category | Defects | Percentage | Cumulative |
|---:|---|---:|---:|---:|
| 1 | security | 6 | 37.5% | 37.5% |
| 2 | business-rule | 4 | 25.0% | 62.5% |
| 3 | data-integrity | 2 | 12.5% | 75.0% |
| 4 | functionality | 2 | 12.5% | 87.5% |
| 5 | validation | 2 | 12.5% | 100.0% |

![Pareto chart of defects by category](../evidence/pareto.png)

Interpretation: security and business-rule defects make up 10 of 16 issues (62.5%), so prevention should first strengthen secure configuration/dependency checks and centralize/test business transitions. Adding data-integrity reaches 75%; these fewer defects have high impact, including DEF-016, so priority must consider severity as well as frequency. Pareto frequency is not a substitute for risk scoring.

## Consolidated findings register

Severity uses the project's defect labels where an issue exists; `Info/control` means an observation or verified control rather than a confirmed defect.

| Area | Finding and evidence | Root cause | Severity | Risk | Fix / current disposition |
|---|---|---|---|---|---|
| API | End date before start date is accepted (DEF-001) | No server-side date-order validation before create | Major | PR2 | Validate parsed dates and reject `end < start`; retain 3-point BVA |
| API | Duration can exceed remaining balance (DEF-002) | Apply path does not compare duration with the matching balance | Major | PR1, PR2 | Central validation/service; reject above-balance requests without writes |
| API | Non-date input produces HTTP 500 (DEF-003) | Raw date text reaches ORM/date conversion without handled validation | Major | PR3 | Django form/serializer validation and documented 4xx response |
| API | Empty rejection reason is accepted (DEF-004) | View stores the supplied string without `strip()`/required validation | Major | PR7 | Reject missing/blank reason before any state change |
| API / Security | Approve and cancel mutate state on GET (DEF-005) | State-changing views lack POST-only enforcement and buttons are links | Major | PR6 | Use POST forms, CSRF token, and `require_POST`; keep negative method tests |
| API | Approved/partial date overlaps can bypass detection (DEF-009) | Query checks only Pending records and whether the new start lies inside an existing range | Major | PR4 | Use active statuses and complete interval intersection: existing start ≤ new end and existing end ≥ new start |
| API | Validation rejections return 200/404 instead of a consistent validation 4xx | Browser-oriented views double as API endpoints without an API error contract | Minor | PR3 | Separate/define API responses and update OpenAPI status codes |
| Accessibility | Insufficient color contrast across logged-in screens | Original palette selected visually similar foreground/background colors without contrast gates | Moderate | PR9 | Fixed shared/apply colors; finish remaining screens and enforce ≥4.5:1 |
| Accessibility | Missing main landmark/content outside landmarks | Shared layout used generic containers instead of semantic page regions | Moderate | PR9 | Shared layout now uses header/main/footer; keep axe regression tests |
| Accessibility | Missing level-one heading on several screens | Page titles used styling/heading levels without a semantic h1 requirement | Moderate | PR9 | Apply screen fixed; add one meaningful h1 to every remaining screen |
| Security | Six automated access decisions matched the role matrix | Server-side login, ownership, and superuser checks are present | Info/control | PR5 | Preserve SEC-ACCESS tests and extend when routes/roles change |
| Security | Hard-coded secret and DEBUG enabled (DEF-010) | Development configuration was committed as runtime configuration | Critical | PR8 | Environment-based secret/debug values and production deployment settings |
| Security | CSP header missing (DEF-012; ZAP Medium) | No CSP configuration and external/inline resources were not inventoried | Major | PR8 | Add tested CSP report-only, reduce sources, then enforce |
| Security | Third-party assets lack full SRI/version pinning (DEF-013) | Templates independently reference CDN assets; some are unpinned or lack integrity hashes | Major | PR8 | Serve installed assets locally or pin exact versions with verified SRI |
| Security | Server version disclosed and static CSS lacks nosniff (DEF-014) | Assessment uses development server/static serving with inconsistent response hardening | Minor | PR8 | Production server/proxy, suppressed version, consistent nosniff header; rescan production-like build |
| Security | Production pins had known advisories (DEF-015) | Patch versions were not kept current and no recurring dependency gate existed | Major | PR8 | Updated Django 5.2.17, Pillow 13.0.0, sqlparse 0.6.0; clean audit; add CI/scheduled audit |
| Security | CSRF cookie is readable; session cookie is HttpOnly; Secure is off on local HTTP | Django defaults are used and assessment is HTTP-only | Low/review | PR6, PR8 | Keep session HttpOnly; enable Secure for both cookies under HTTPS; enable CSRF HttpOnly only if client design permits |
| Security | ZAP flags a user-controllable option attribute on apply | Selected leave type is rendered back into a template attribute; passive scan cannot prove exploitability | Informational | PR8 | Keep auto-escaping, review template, and add special-character regression if inputs change; not claimed as XSS |
| Performance | All four `/balance/` runs pass p95 ≤500 ms and failures <1% | Read-only query/template path is small enough for tested local workloads | Info/control | PR1 / EC4 | Retain raw summaries and rerun after code/database/deployment changes |
| Performance | 1-VU throughput varied 99.58 to 70.22 req/s; individual maxima exceeded one second | Older shared host/runtime scheduling causes variability and tail outliers hidden by p95 | Minor observation | PR1 / EC4 | Keep repeated runs, report max alongside p95, control background load; do not generalize beyond this host |
| Performance | 5-VU p95 rose to 94–96 ms without SQLite errors | CPU/template contention increased latency; chosen operation performs reads, not lock-prone writes | Info/scope limit | PR1 / EC4 | Test a write workload separately before making claims about SQLite write concurrency |
| Recovery | Failed application save commits balance deduction; retry deducts again (DEF-016) | Multi-record approval lacked atomic transaction and failure injection coverage | Critical | PR1 | Fixed with atomic transaction/row locks; B10 passes; issue closed |

## Priority conclusions

1. Continue regression coverage for fixed DEF-016 because it was a demonstrated Critical data-integrity failure, even though data-integrity is not the largest Pareto category.
2. Fix DEF-007 by centralizing all approval entry points on the same atomic operation; otherwise the custom route and Django admin remain behaviorally inconsistent.
3. Address the security cluster systematically: production settings/secrets, dependency gate, CSP, and local/pinned frontend assets.
4. Continue validation/business-rule fixes using the existing EP, BVA, decision-table, and state-transition tests as executable acceptance criteria.

## Current issue state and historical snapshot

The saved `evidence/reports/issues_snapshot.json` and Pareto chart capture all 16 defects before closures and are retained as historical analysis evidence. Live GitHub state verified on 29 November 2026 is **13 open and 3 closed**. Open defects comprise 2 critical, 8 major and 3 minor issues. DEF-006, DEF-015 and DEF-016 are fixed and closed.

The Pareto category totals remain based on all 16 discovered defects, which is appropriate for root-cause prevention analysis; closure does not erase a discovered defect from the Pareto dataset.

DEF-011 is **confirmed, minor severity, low priority, open**. Triage decision: keep the issue open as a low-priority product decision. The product owner can add supported routes with access tests or remove the unused views/templates. Direct-call tests cover implementation behavior but do not make these screens reachable.
