# Exit criteria

The three criteria marked RELEASE are reported as actual versus target in the final decision. EC1 and EC2 address the two Critical product risks; EC3 addresses High access/security risks.

| ID | Type | Target | Linked risks | Release criterion |
|----|------|--------|--------------|-------------------|
| EC1 | Functional | 100% of Critical/High business-rule tests pass and zero open critical or major defects linked to PR1, PR2, PR4 or PR7 | PR1, PR2, PR4, PR7 | RELEASE |
| EC2 | Coverage/traceability | 100% statement, 100% branch, and FR1–FR10 each traced to a passing test | PR1, PR2, PR4 | RELEASE |
| EC3 | Security | All role checks pass and zero state changes caused by GET | PR5, PR6 | RELEASE |
| EC4 | Performance | p95 at most 500 ms and under 1% unexpected failures at 1 and 5 VUs | PR1 | No |
| EC5 | Accessibility | On the selected fixed screen, zero serious/critical axe violations and Lighthouse accessibility at least 90 | PR9 | No |
| EC6 | Mutation | Generic mutation score at least 80%, with all custom business-rule operators killed | PR1, PR2, PR4 | No |

## Confirmation of provisional targets

- EC4 remained 500 ms p95 and under 1% unexpected failures; the justification was recorded before testing in `docs/PERFORMANCE_REPORT.md`.
- EC5 remained zero serious/critical axe violations and Lighthouse accessibility at least 90 on the fixed screen.
- EC6 was confirmed at 80% after the first generic run scored 72.4%; the final score was 88.3%, so the threshold detects loss of the added tests without claiming that every surviving mutant is killable.

## Actual versus target, 29 November 2026

| ID | Actual | Result |
|----|--------|--------|
| EC1 | Expected failures remain; DEF-001, DEF-002, DEF-004, DEF-007 and DEF-009 are open against the named risks. | Not met |
| EC2 | 683/683 statements (100%), 120/120 branches (100%), and 10/10 functional requirements traced. | Met |
| EC3 | Six access checks pass, but DEF-005 confirms approve and cancel change state on GET. | Not met |
| EC4 | Four 70-second k6 runs passed: p95 14.27–96.24 ms and 0.00% unexpected failures. | Met within tested scope |
| EC5 | Fixed apply screen: axe 0 violations and Lighthouse accessibility 100. | Met for defined target |
| EC6 | 278/315 generic mutants killed (88.3%) and 9/9 custom operators killed. | Met |

EC1 and EC3 are not met. **Release decision: HOLD.** Current residual risk and required treatment for every registered risk are recorded in `docs/RISK_REGISTER.md` and summarized in `docs/TEST_COMPLETION_REPORT.md`.
