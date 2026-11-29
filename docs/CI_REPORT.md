# CI and mutation gate report

## Quality workflow on `main`

`.github/workflows/quality-gate.yml` runs on pull requests targeting `main` and defines four jobs/checks: `tests`, `e2e`, `mutation`, and `sonar`. A green workflow run is shown in `evidence/Screenshots/A08_ci_workflow_green.png`.

The branch-protection capture `evidence/Screenshots/A08_branch_protection.png` shows one required status check, “Unit and API tests with coverage”. It does not show all four current workflow checks as required. The workflow and green-run evidence exist; branch protection remains incomplete against the four-check requirement.

## Mutation threshold and result

The workflow runs the nine custom business-rule operators, mutmut on four business-rule views, exports the report, and enforces an 80% minimum through `scripts/check_mutation.py`. The recorded mutation result is 278/315 generic mutants killed (88.3%) and 9/9 custom operators killed. Survivor analysis is in `docs/MUTATION_REPORT.md`.

Correct screenshot paths are `evidence/Screenshots/A05_mutation_baseline.png`, `A06_mutation_custom.png`, and `A07_mutation_final.png`.

## Evidence limits

The screenshot supports a successful workflow run but does not provide per-job logs. Branch protection does not show the four checks required together. Update the protection rule and capture all four required checks to close this gap.
