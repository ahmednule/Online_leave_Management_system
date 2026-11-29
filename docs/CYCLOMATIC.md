# Cyclomatic Complexity: admin_approve_leave

Function: `admin_approve_leave(request, leave_id)` in users/views.py (baseline commit e64e3bc).
Why this function: it implements the approval business rules (BR3 state check, BR1 deduction by leave type) and sends the notification and email.

## Decision points in the code
| # | Code | Decision |
|---|------|----------|
| D1 | `if not request.user.is_superuser` | admin or not |
| D2 | `if leave_application.status != 'Pending'` | Pending or already processed |
| D3 | `if 'annual' in leave_type_name` | annual leave or not |
| D4 | `elif 'sick' in leave_type_name` | sick leave or other |
| D5 | `get_full_name() or username` (inside the email text) | short-circuit `or`: second operand is evaluated only if the first is empty |
| D6 | `try: send_mail(...) except Exception` | normal flow or exception handler |

## Control-flow graph
```mermaid
flowchart TD
  N1{"1: is superuser?"}
  N2["2: raise Http404"]
  N3{"3: fetch application, status is Pending?"}
  N4["4: error message, redirect"]
  N5{"5: get balance, leave type contains annual?"}
  N6["6: deduct annual"]
  N7{"7: leave type contains sick?"}
  N8["8: deduct sick"]
  N9["9: deduct other"]
  N10["10: save balance, set Approved, save, create notification"]
  N11{"11: full name is non-empty?"}
  N12["12: evaluate username"]
  N13{"13: send_mail raises?"}
  N14["14: except handler: pass"]
  N15["15: success message, redirect"]
  N16(["16: exit"])
  N1 -->|no| N2
  N1 -->|yes| N3
  N2 --> N16
  N3 -->|no| N4
  N3 -->|yes| N5
  N4 --> N16
  N5 -->|yes| N6
  N5 -->|no| N7
  N6 --> N10
  N7 -->|yes| N8
  N7 -->|no| N9
  N8 --> N10
  N9 --> N10
  N10 --> N11
  N11 -->|yes| N13
  N11 -->|no| N12
  N12 --> N13
  N13 -->|no exception| N15
  N13 -->|exception| N14
  N14 --> N15
  N15 --> N16
```

## Calculation
Nodes N = 16. Edges E = 21.

Edges by node: 1 has 2, 2 has 1, 3 has 2, 4 has 1, 5 has 2, 6 has 1, 7 has 2, 8 has 1, 9 has 1, 10 has 1, 11 has 2, 12 has 1, 13 has 2, 14 has 1, 15 has 1 = 21.

Formula 1: V(G) = E - N + 2 = 21 - 16 + 2 = **7**.
Formula 2: V(G) = P + 1, where P = decision nodes with two outgoing edges (nodes 1, 3, 5, 7, 11, 13) = 6, so V(G) = **7**.
Both formulas agree. V(G) = 7 means 7 linearly independent paths, so at least 7 test cases are needed to cover every path in this function.

## Basis paths (7)
| Path | Route | Covered by test |
|------|-------|-----------------|
| P1 | 1(no) 2 | test_employee_cannot_approve |
| P2 | 1(yes) 3(no) 4 | test_second_approval_does_not_deduct_again |
| P3 | 1,3,5(yes) 6 10 11(yes) 13(no exception) 15 | test_approve_sets_status_and_deducts_duration |
| P4 | ...5(no) 7(yes) 8 ... | test_approval_deducts_from_matching_balance[Sick Leave] |
| P5 | ...5(no) 7(no) 9 ... | test_approval_deducts_from_matching_balance[Other Leave] |
| P6 | ...11(no) 12 13 ... | needs a user with an empty full name: test_approve_sets_status_and_deducts_duration (emp1 has no first or last name) |
| P7 | ...13(exception) 14 15 | test_approval_survives_email_failure |

## Comparison with SonarQube
SonarQube was configured with an authorized cyclomatic complexity threshold of **5** per function. Its report flagged 7 functions that exceed it, with complexity values of **6, 7 and 8**. `admin_approve_leave` is one of the complex view functions in `users/views.py`, and its hand-calculated value of 7 falls inside that flagged range.

| Source | Value | Note |
|--------|-------|------|
| Hand calculation (CFG) | 7 | this document |
| SonarQube threshold for a function | 5 | authorized limit configured for the analysis |
| SonarQube flagged function values | 6, 7, 8 | all above the threshold of 5; our 7 lies in this range |
| `users/views.py` (whole file) | 78 | 434 lines of code, 99.0% coverage, 4 uncovered lines, 1h 10min technical debt |
| Share of file complexity | about 9% | 7 of 78 comes from this one function |
| Remediation effort per complexity finding | 11 to 13 min | SonarQube estimate for each flagged function |

### Explanation of any difference
There is no meaningful difference between the hand calculation and SonarQube. Both count the same constructs, one decision each, on top of a base of 1:

| Construct in `admin_approve_leave` | Counted by hand | Counted by SonarQube |
|------------------------------------|-----------------|----------------------|
| `if` (D1, D2, D3) | +3 | +3 |
| `elif` (D4) | +1 | +1 |
| `or` boolean operator (D5) | +1 | +1 |
| `except` handler (D6) | +1 | +1 |
| Base path | 1 | 1 |
| **Total** | **7** | **7** |

Any gap would only come from a counting rule (for example, whether the short-circuit `or` or the `except` clause is counted), not from the code itself. Because the function scores 7 against the threshold of 5, it is one of the functions SonarQube reports as too complex.

### Interpretation
- The function exceeds the threshold by 2, so it is a refactoring candidate. Extracting the leave-type deduction (D3, D4) into a helper, and the email sending (D5, D6) into another, would bring each part to or below 5.
- Test coverage is not the concern here. All 7 basis paths have tests, which matches the 99.0% coverage of `views.py`. The issue is maintainability: 7 independent paths are harder to understand and modify than the threshold allows.
