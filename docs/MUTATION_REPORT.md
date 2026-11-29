# Mutation Testing Report

**Project:** Online Leave Management System (Django 5.2.17, SQLite)
**Course task:** SE3002 Software Quality Engineering, final project, mutation analysis
**Code under mutation:** `apply`, `cancel_leave`, `admin_approve_leave`, `admin_reject_leave` in `users/views.py`
**Tools:** mutmut 3 (generic operators), `scripts/custom_mutants.py` (business-rule operators), pytest

---

## 1. How mutation testing works

Line coverage shows which lines the tests execute. It does not show whether the tests would notice if those lines were wrong. Mutation testing checks that.

1. The tool makes one small change to the source, called a *mutant* (for example `!=` becomes `==`, an argument is deleted, a string is altered).
2. The test suite runs against the mutant.
3. If at least one test fails, the mutant is **killed**: the suite noticed the change.
4. If all tests still pass, the mutant **survived**. That means a missing test, a weak assertion, or a change that does not alter behaviour (an *equivalent mutant*).

**Mutation score = killed / (killed + survived).** A high score means the tests assert behaviour, not just run code.

---

## 2. Setup

| Item | Value |
|---|---|
| Environment | Ubuntu on WSL2 (mutmut 3 needs `fork`, which native Windows lacks) |
| Python | 3.12 |
| Tool | mutmut 3 |
| Tests | `tests/team` (uses the fast MD5 hasher from `conftest.py`) |
| Config | `setup.cfg`, section `[mutmut]` |

```ini
[mutmut]
source_paths=users/views.py
pytest_add_cli_args_test_selection=tests/team/
pytest_add_cli_args=--deselect=tests/team/api/test_api_zz_spec_coverage.py::test_api_coverage_criteria
also_copy=
    manage.py
    conftest.py
    pytest.ini
    templates/
    static/
    leave_management_system/
    users/
    tests/
```

mutmut 3 copies the project into `mutants/` and runs pytest there, so everything the tests need (settings, templates, `conftest.py`) is listed in `also_copy`.

### 2.1 One deselected test

`test_api_coverage_criteria` is excluded from mutmut runs only. It is an aggregate check that runs last (the `zz` in its name) and reads lists filled by the earlier API tests. mutmut runs tests in subsets, so those lists are empty and the check fails on unmodified code ("failed to collect stats"). The test verifies coverage of the API specification, not the behaviour of `users/views.py`, so it could never kill a mutant. It still runs in the normal `pytest` run and in CI.

### 2.2 Decorated functions

mutmut 3 does not mutate decorated functions. The first attempt mutated only `register`, `user_login` and `user_logout` (152 mutants: 53 killed, 99 survived). None of the four business-rule views were included, because they carry `@login_required`. That run was discarded and is not the baseline.

Workaround, applied only to a disposable copy in WSL (the real repository is never changed): `scripts/prep_mutation.py` splits each of the four views into

* a thin decorated wrapper that keeps the original name and decorator, and
* an undecorated `<name>_body` function that holds the original code.

Behaviour is unchanged (the suite gives the same result before and after the split) and mutmut can now mutate the bodies, which appear as `x_apply_body`, `x_cancel_leave_body`, `x_admin_approve_leave_body` and `x_admin_reject_leave_body`.

```bash
~/sync.sh
python ~/prep_mutation.py
rm -rf mutants
mutmut run "users.views.x_apply_body__*" "users.views.x_cancel_leave_body__*" \
           "users.views.x_admin_approve_leave_body__*" "users.views.x_admin_reject_leave_body__*"
mutmut export-cicd-stats
```

---

## 3. Baseline score

| Function | Mutants | Killed | Survived |
|---|---|---|---|
| `apply` | 92 | 79 | 13 |
| `cancel_leave` | 38 | 26 | 12 |
| `admin_approve_leave` | 95 | 67 | 28 |
| `admin_reject_leave` | 90 | 56 | 34 |
| **Total** | **315** | **228** | **87** |

**Baseline score: 228 / 315 = 72.4 %.**

The JSON from `mutmut export-cicd-stats` shows `total: 467`. The extra 152 mutants belong to the discarded first run (`register`, `user_login`, `user_logout`); they were never checked in this run and are excluded from the score.

Evidence: `evidence/screenshots/A05_mutation_baseline.png`.

---

## 4. Custom mutation operators

mutmut has no plugin system and its operators are generic, so they do not know the project's business rules. `scripts/custom_mutants.py` applies each rule-specific mutation to a **temporary copy** of the repository (the real files are never touched), runs `pytest tests/team -x`, and reports KILLED (a test failed) or SURVIVED (all tests passed).

| # | Operator | Change | Business rule targeted |
|---|---|---|---|
| 1 | `guard_cancel_flip` | `status != 'Pending'` to `== 'Pending'` in `cancel_leave` (line 222) | Only a Pending leave can be cancelled |
| 2 | `guard_approve_flip` | same flip in `admin_approve_leave` (line 237) | Only a Pending leave can be approved |
| 3 | `guard_reject_flip` | same flip in `admin_reject_leave` (line 296) | Only a Pending leave can be rejected |
| 4 | `clamp_annual_removed` | `max(0, annual_leave - duration)` to `annual_leave - duration` (line 247) | Annual balance never goes below zero |
| 5 | `clamp_sick_removed` | same for sick leave (line 249) | Sick balance never goes below zero |
| 6 | `clamp_other_removed` | same for other leave (line 251) | Other balance never goes below zero |
| 7 | `leave_type_swap` | swaps the `annual` and `sick` keyword tests (lines 246, 248) | Each leave type deducts only its own balance |
| 8 | `overlap_start_lte_to_lt` | `start_date__lte` to `start_date__lt` (line 64) | A leave that starts on the first day of an existing pending leave overlaps |
| 9 | `overlap_end_gte_to_gt` | `end_date__gte` to `end_date__gt` (line 65) | A leave that starts on the last day of an existing pending leave overlaps |

The three state guards have identical text (lines 222, 237, 296), so the script mutates the n-th occurrence to test each view's guard on its own.

### 4.1 Results

| Operator | Before new tests | After new tests |
|---|---|---|
| `guard_cancel_flip` | SURVIVED | KILLED |
| `guard_approve_flip` | KILLED | KILLED |
| `guard_reject_flip` | KILLED | KILLED |
| `clamp_annual_removed` | SURVIVED | KILLED |
| `clamp_sick_removed` | SURVIVED | KILLED |
| `clamp_other_removed` | SURVIVED | KILLED |
| `leave_type_swap` | KILLED | KILLED |
| `overlap_start_lte_to_lt` | KILLED | KILLED |
| `overlap_end_gte_to_gt` | SURVIVED | KILLED |
| **Killed** | **4 / 9** | **9 / 9** |

Why five survived at first:

* `guard_cancel_flip`: both branches of the guard redirect to `notifications`, so a test that only checks the redirect cannot tell them apart. The saved status has to be checked.
* `clamp_*_removed`: no test approved a leave longer than the remaining balance, so `max(0, ...)` never changed an outcome.
* `overlap_end_gte_to_gt`: no test applied for a leave that starts exactly on the last day of an existing pending leave.

Evidence: `evidence/screenshots/A06_mutation_custom.png` (4 / 9, before the new tests).

---

## 5. Analysis of surviving mutants

Verdicts:

* **Equivalent**: the change cannot alter observable behaviour, so no test can kill it.
* **Missing test**: no existing test exercises that line, branch or value.
* **Weak assertion**: a test runs the line but does not assert on the thing that changed.

### 5.1 Baseline survivors that the new tests killed

| Mutant | What changed | Verdict | Killed by |
|---|---|---|---|
| `apply_38`, `apply_39` | overlap error text wrapped in `XX..XX` / lower-cased | Weak assertion | overlap tests assert the exact message |
| `apply_67` | `message=message` removed from `create()` | Weak assertion | `test_apply_success_saves_pending_application` |
| `apply_73` | success message replaced by `None` | Weak assertion | same test |
| `apply_76`, `77`, `78` | success text wrapped / lower-cased / upper-cased | Weak assertion | same test |
| `cancel_16`, `19`, `20`, `21` | "only pending can be cancelled" message changed | Weak assertion | `test_cancel_non_pending_is_refused` |
| `cancel_30`, `33`, `34`, `35` | cancel success message changed | Weak assertion | `test_cancel_pending_sets_cancelled` |
| `approve_16`, `19`, `20`, `21` | "already processed" message changed | Weak assertion | `test_approve_non_pending_changes_nothing` |
| `approve_39`, `49`, `56` | `max(0, ...)` to `max(1, ...)` for annual, sick, other | Missing test | clamp tests (balance ends at exactly 0) |
| `approve_63` | `approved_at = None` | Weak assertion | `test_approve_records_approver_time_notification_and_email` |
| `approve_68`, `69`, `78`, `79`, `80` | email subject / body replaced or re-cased | Weak assertion | same test (subject, recipient, body) |
| `approve_86`, `89`, `90`, `91` | approve success message changed | Weak assertion | same test |
| `reject_18`, `21`, `22` | "Invalid request method." message changed | Weak assertion | `test_reject_by_get_is_refused` |

That is 51 of the 87 baseline survivors killed by assertion-strengthening and missing-case tests.

### 5.2 Survivors after the new tests (37)

| Mutant | What changed | Verdict | Comment |
|---|---|---|---|
| `apply_41`, `44`, `47`, `50`, `51` | overlap page loses or renames its `leave_types` context | Missing test | killable: assert `response.context["leave_types"]` after an overlap refusal |
| `apply_68` | `status='Pending'` removed from `create()` | **Equivalent** | `LeaveApplication.status` has `default=PENDING`, so the argument is redundant |
| `cancel_7`, `8`, `9`, `10` | `Http404` message changed | Missing test | the test client cannot see 404 messages; killable by calling the view directly and comparing `str(exc.value)` |
| `approve_2`, `3`, `4`, `5` | admin 404 message changed | Missing test | same technique as above |
| `reject_2`, `3`, `4`, `5` | admin 404 message changed | Missing test | same technique |
| `approve_70`, `82`, `83` | `from_email` set to `None`, wrapped or upper-cased | Weak assertion | killable by patching `send_mail` and asserting its keyword arguments |
| `approve_72`, `77`, `84` | `fail_silently` set to `None`, removed, or `False` | Weak assertion | invisible with the in-memory test mail backend; killable by asserting the call arguments |
| `approve_81` | greeting `a or b` becomes `a and b` | Weak assertion | killable by asserting the exact email body |
| `reject_11`, `13`, `16` | default of a missing `rejection_reason` changed (`None`, omitted, `'XXXX'`) | Defect path | only observable when the reason field is absent, which is the behaviour of known defect DEF-004; a test locking in the current behaviour would contradict the planned fix |
| `reject_61`, `62`, `65`, `67`, `72`, `76`, `77`, `78`, `79` | changes inside the rejection email block | Weak assertion (expected) | same cause as `approve_70` to `84`: sender, `fail_silently` and wording of the email are not asserted |

Of these, 24 are killable with the techniques shown above (direct-call 404 tests, the leave-type context test, and `send_mail` argument tests). One is equivalent (`apply_68`), and three sit on the DEF-004 path.

### 5.3 Strict xfail tests

Several defect tests are marked `xfail(strict=True)`. With strict mode an unexpected pass is reported as a failure. If a mutant accidentally fixes a known defect, its xfail test starts to pass, the run fails, and that mutant counts as **killed**. This is intended, and it is why some killed mutants are not caught by an ordinary assertion.

---

## 6. New tests

All new tests are in `tests/team/test_mutation_killers.py` (29 tests; the suite went from 204 to 233 passing, with 29 expected failures unchanged). They are grouped by business rule:

| Rule | What the tests assert |
|---|---|
| Pending guard, cancel | a Pending leave becomes `Cancelled` with the success message; Approved, Rejected and Cancelled leaves are refused and unchanged; another user's leave gives 404 |
| Balance clamp | approving a leave longer than the balance leaves exactly 0 for annual, sick and other |
| Leave-type routing | each type deducts only its own balance (17/20/20, 20/17/20, 20/20/17) |
| Approve side effects | status, `approved_by`, `approved_at`, notification text, email subject, recipient and duration text; non-Pending leaves change nothing; employee gets 404 |
| Reject side effects | status, `rejected_by`, `rejected_at`, notification text, email with `Reason:`; GET refused; non-Pending leaves unchanged; employee gets 404 |
| Overlap | starting on the first, middle and last day of a pending leave is refused; the days just before and after are accepted; Approved leaves and other users' leaves are ignored |
| Apply | stored message, dates, type and status; success message text |

---

## 7. Final score

| | Killed | Survived | Score |
|---|---|---|---|
| Baseline | 228 | 87 | 72.4 % |
| Final | **278** | **37** | **88.3 %** (278 / 315) |

Final score per function:

| Function | Killed / mutants | Score |
|---|---|---|
| `apply` | 86 / 92 | 93.5 % |
| `cancel_leave` | 34 / 38 | 89.5 % |
| `admin_approve_leave` | 84 / 95 | 88.4 % |
| `admin_reject_leave` | 74 / 90 | 82.2 % |

Custom operators: **9 / 9 killed** (was 4 / 9). At the final mutation run, the suite reported 233 passed and 29 xfailed; current main reports 235 passed and 28 xfailed after DEF-006 was fixed.

The score rose by 15.9 points. The mutants that were easiest to kill were weak assertions on flash messages, saved fields and email content, where a test already ran the line but never checked its result. The weakest area is `admin_reject_leave`, mainly because of the email block and the DEF-004 default value. The remaining survivors fall into three groups: message and email details that need direct-call or mocked-call assertions, one equivalent mutant, and three on the DEF-004 path.

Evidence: `evidence/screenshots/A07_mutation_final.png`.

---

## 8. Limitations

* The score covers four functions of one file, not the whole application.
* mutmut's built-in operators are generic. The custom operators add domain rules, but there are only nine, and they work by text replacement, so they depend on the exact source text.
* Equivalent mutants cannot be killed, so 100 % is not expected.
* Because mutmut skips decorated functions, the measurement was taken on a behaviour-preserving split of the code in a temporary copy.
* Mutation runs take minutes, so the CI gate uses a threshold set below the measured score (see `docs/CI_REPORT.md`).

---

## 9. Reproduction

1. Windows: `pytest -q -W ignore` (current result: 235 passed, 28 xfailed).
2. Ubuntu (WSL): `~/sync.sh`, `python ~/prep_mutation.py`, then the `mutmut run` command from section 2.2.
3. `mutmut export-cicd-stats` and read `mutants/mutmut-cicd-stats.json`.
4. Windows: `python scripts\custom_mutants.py`.
5. To inspect a survivor: `mutmut show users.views.<mutant name>`.
