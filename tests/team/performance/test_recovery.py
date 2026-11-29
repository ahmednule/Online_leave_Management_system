"""Controlled failure-and-recovery test for approval atomicity (PR1)."""
from unittest.mock import patch

import pytest

from users.models import LeaveApplication, LeaveBalance, Notification


def annual_balance(user):
    return LeaveBalance.objects.get(user=user).annual_leave


def test_approval_failure_rolls_back_and_retry_applies_once(
    admin_client, employee, pending_application
):
    """A failed approval changes nothing; one retry deducts exactly once."""
    approve_url = f"/leaves/admin/{pending_application.id}/approve/"

    with patch.object(
        LeaveApplication,
        "save",
        side_effect=RuntimeError("simulated application database write failure"),
    ):
        with pytest.raises(RuntimeError, match="simulated application database write failure"):
            admin_client.get(approve_url)

    pending_application.refresh_from_db()
    status_after_failure = pending_application.status
    balance_after_failure = annual_balance(employee)
    notifications_after_failure = Notification.objects.filter(user=employee).count()

    retry_response = admin_client.get(approve_url)
    pending_application.refresh_from_db()

    observed_lifecycle = (
        status_after_failure,
        balance_after_failure,
        notifications_after_failure,
        pending_application.status,
        annual_balance(employee),
        Notification.objects.filter(user=employee).count(),
    )
    expected_lifecycle = ("Pending", 20, 0, "Approved", 17, 1)

    assert retry_response.status_code == 302
    assert observed_lifecycle == expected_lifecycle
