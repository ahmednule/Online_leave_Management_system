# Evidence screenshots

All screenshots were taken by a project member on their own screen and are not edited. Numbers are in the order they were taken. Gaps in the numbering are screenshots that were not needed.

| File | What it shows | Report section |
|------|---------------|----------------|
| 01_login_page.png | Application running locally, login page | Scope and baseline |
| 02_baseline_tag.png | Baseline commit tagged in Git | Scope and baseline |
| 03_setup_doc.png | Setup document with install, seed and reset commands | Scope and baseline |
| 04_test_basis.png | Test basis: requirements, rules, roles, shared records | Scope and baseline |
| 06_balance_before.png | Employee leave balance before applying | Workflow 1 (manual check of baseline) |
| 07_application_submitted.png | Leave application submitted, status Pending | Workflow 1 |
| 08_admin_pending_list.png | Admin list showing the pending application | Workflow 2 |
| 09_admin_approved.png | Admin approves the application | Workflow 2 |
| 10_balance_after.png | Employee balance after approval | Workflow 2 |
| 11_first_pytest_run.png | First pytest run (smoke test) | White-box unit testing |
| 12_workflow1_tests.png | Workflow 1 tests running | White-box unit testing |
| 13_defect_tests_failing.png | Defect tests failing before marking | Defect management |
| 14_labels.png | GitHub Issue labels (severity, priority, status, category) | Defect management |
| 15_defect_issues.png | Defect Issues logged in GitHub | Defect management |
| 16_defect_tests_xfail.png | Defect tests marked as expected failures | Defect management |
| 17_workflow2_tests.png | Workflow 2 tests running | White-box unit testing |
| 18_four_issues.png | Four defect Issues logged | Defect management |
| 19_risk_register.png | Risk register | Risk register and exit criteria |
| 20_exit_criteria.png | Exit criteria | Risk register and exit criteria |
| 21_traceability.png | Traceability matrix, first version | Test plan and traceability |
| 22_test_plan.png | Test plan | Test plan and traceability |
| 23_coverage_baseline.png | Coverage baseline before our tests (47%) | White-box unit testing |
| 24_coverage_views_html.png | Coverage report for views.py before our tests | White-box unit testing |
| 25_cancel_access_tests.png | Cancel and access tests running | White-box unit testing |
| 26_five_issues.png | Five defect Issues logged | Defect management |
| 27_traceability_v2.png | Traceability matrix, second version | Test plan and traceability |
| 28_coverage_after_batch1.png | Coverage after the first batch of tests | White-box unit testing |
| 29_coverage_after_batch2.png | Coverage after the second batch (93.6%) | White-box unit testing |
| 30_eight_issues.png | Eight defect Issues logged | Defect management |
| 32_generator_before_after.png | Test data generator output before and after changing two constraints | Automated test data generation |
| 33_api_tests.png | API tests driven by generated data | API and integration testing |
| 43_uc1_playwright.png | Playwright run, use case 1 (apply for leave) | Use case tests |
| 44_uc2_uc3_playwright.png | Playwright run, use cases 2 and 3 (cancel, approve) | Use case tests |
| 45_uc4_uc5_playwright.png | Playwright run, use cases 4 and 5 (reject, view balance) | Use case tests |
| 46_uc6_playwright.png | Playwright run, use case 6 (login and logout) | Use case tests |
| 47_usability_axe_run.png | Usability tests and axe-core scan running | Usability and accessibility |
| 48_lighthouse_apply.png | Lighthouse result, apply screen, before the fix | Usability and accessibility |
| 48_lighthouse_balance.png | Lighthouse result, balance screen, before | Usability and accessibility |
| 48_lighthouse_example.png | Lighthouse result, example screen, before | Usability and accessibility |
| 48_lighthouse_leave.png | Lighthouse result, leave detail screen, before | Usability and accessibility |
| 48_lighthouse_login.png | Lighthouse result, login screen, before | Usability and accessibility |
| 49_lighthouse_apply_after.png | Lighthouse result, apply screen, after the fix | Usability and accessibility |
| 50_axe_apply_after.png | axe-core result, apply screen, after the fix | Usability and accessibility |
| 51_coverage_final_99_statement_100_branch.png | Terminal: 204 passed, 29 xfailed and the coverage table (99% statement, 100% branch) | White-box unit testing |
| 52_coverage_views_html_final.png | Coverage report for views.py after our tests, only lines 484-487 missing | White-box unit testing |

| A01_sonar_overview_after_refresh.png | SonarQube Projects page after the coverage refresh: gate Failed, 92.8% coverage | Static analysis (SonarQube) |
| A02_sonar_duplicates.png | SonarQube duplications overview | Static analysis (SonarQube) |
| A03_sonar_function_complexity.png | SonarQube function-complexity issue (rule python:FunctionComplexity) | Static analysis (SonarQube) |
| A04_sonar_coverage.png | SonarQube coverage overview | Static analysis (SonarQube) |
| A05_mutation_baseline.png | mutmut baseline run: 228 killed, 87 survived | Mutation analysis |
| A06_mutation_custom.png | Custom business-rule mutation operators: 4 of 9 killed before the new tests | Mutation analysis |
| A07_mutation_final.png | mutmut final run: 278 killed, 37 survived, score 88.3% | Mutation analysis |
| A08_branch_protection.png | Branch protection rule on main: pull request required, status check Unit and API tests with coverage required | CI quality gate |
| A12_sonar_early_run_new_code_failed.jpg | Early SonarQube run: new-code gate Failed, 0.0% coverage on new lines, complexity issues in scripts | Static analysis (SonarQube) |
