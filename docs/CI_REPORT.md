# CI and mutation gate report

## Quality workflow on `main`

`.github/workflows/quality-gate.yml` runs on every pull request targeting `main` and defines four checks: `tests`, `e2e`, `mutation`, and `sonar`. The workflow blocks on a failed command and contains no `continue-on-error` or `|| true` escape hatch.

The current gates are:

- Unit/API/recovery suite and 100% coverage threshold.
- Playwright end-to-end suite.
- 80% minimum generic mutation score and 9/9 custom operators killed.
- SonarQube quality gate: at least 90% coverage, at most 5% duplication, and maintainability rating A.

## Required checks and documented failure-to-pass PR

`evidence/screenshots/A09a_fix_pr_failing.png` records PR #21 with failing required checks at commit `ebc1739`. `evidence/screenshots/A09b_fix_pr_passing.png` records the same PR after fix commit `9e644f6`, with all four required checks successful. The passing screenshot shows the current `tests`, `e2e`, `mutation`, and `sonar` checks as required.

PR #24 independently completed all four checks before merge. Evidence of an earlier green workflow and branch-protection configuration is retained in `evidence/screenshots/A08_ci_workflow_green.png` and `evidence/screenshots/A08_branch_protection.png`; A09 is the later authoritative evidence for the current check names.

## Mutation result

The workflow runs nine custom business-rule operators, mutmut against four business-rule views, exports the result, and enforces an 80% minimum with `scripts/check_mutation.py`. The recorded final result is 278/315 generic mutants killed (88.3%) and 9/9 custom operators killed. Survivor analysis is in `docs/MUTATION_REPORT.md`.

Evidence: `evidence/screenshots/A05_mutation_baseline.png`, `evidence/screenshots/A06_mutation_custom.png`, and `evidence/screenshots/A07_mutation_final.png`.
