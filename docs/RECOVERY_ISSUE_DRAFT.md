# Recovery Defect Issue Draft

DEF-011 is already used by the dead-code issue. This distinct recovery defect is DEF-016.

Created as GitHub issue [#19](https://github.com/momnakhan24/Online_leave_Management_system/issues/19).

Title: `DEF-016: Approval is not atomic: a failed write leaves the balance deducted and a retry deducts again`

Labels: `bug`, `severity: critical`, `priority: high`, `status: open`, `cat: data-integrity`

```markdown
**Risk:** PR1 - leave balance becomes incorrect
**Operation:** Admin approval of a Pending leave application
**Found by:** Controlled failure-and-recovery pytest using `unittest.mock.patch`
**Evidence:** `tests/team/performance/test_recovery.py`; B09 before correction; B10 after correction

**Steps reproduced by the automated test:**
1. Begin with a Pending three-day annual leave and balance 20.
2. Patch `LeaveApplication.save()` to raise a controlled `RuntimeError` during approval.
3. Inspect persisted state after the failure.
4. Restore the real save method and retry approval once.

**Expected:** After failure the application is Pending and balance remains 20. After one retry it is Approved with balance 17 and one notification.

**Actual before correction:** After failure the application remains Pending but balance is already 17. The retry deducts again, leaving Approved with balance 14.

**Root cause:** `admin_approve_leave` saves `LeaveBalance` before `LeaveApplication`, without an enclosing `transaction.atomic()` block. The first write commits even when the later write fails.

**Impact:** A transient database/application write failure can silently corrupt an employee's leave balance. Retrying the apparently Pending approval compounds the corruption.

**Recommended correction:** Wrap the balance read/change/save, application state change/save, and database notification creation in `transaction.atomic()`. Keep email sending outside the transaction. Remove the strict xfail marker only after the controlled failure test passes.

**Preventive action:** Require atomic transactions and controlled failure tests for every multi-record state transition affecting shared balances.

**Triage:** Confirmed, critical, open.
```
