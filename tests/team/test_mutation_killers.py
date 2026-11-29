"""Tests added to kill surviving mutants (see docs/MUTATION_REPORT.md).

Each group targets a business rule: the Pending state guard, the zero clamp on
balances, leave-type routing, the overlap check, and the recorded side effects.
"""
import pytest
from django.contrib.messages import get_messages
from django.core import mail
from django.urls import reverse

from users.models import LeaveApplication, LeaveBalance, LeaveType, Notification


def approve_url(app):
    return f"/leaves/admin/{app.id}/approve/"


def reject_url(app):
    return f"/leaves/admin/{app.id}/reject/"


def set_balance(user, annual=20, sick=20, other=20):
    LeaveBalance.objects.update_or_create(
        user=user,
        defaults={"annual_leave": annual, "sick_leave": sick, "other_leave": other},
    )


def balance(user):
    return LeaveBalance.objects.get(user=user)


def make_app(user, type_name, start="2026-12-01", end="2026-12-03"):
    return LeaveApplication.objects.create(
        user=user,
        leave_type=LeaveType.objects.get(name=type_name),
        start_date=start,
        end_date=end,
        message="Test",
    )


def texts(response):
    return [str(m) for m in get_messages(response.wsgi_request)]


# ---------- Pending guard: cancel (custom mutant guard_cancel_flip) ----------

def test_cancel_pending_sets_cancelled(employee_client, pending_application):
    response = employee_client.get(reverse("cancel_leave", args=[pending_application.id]))

    pending_application.refresh_from_db()
    assert pending_application.status == "Cancelled"
    assert response.url == reverse("notifications")
    assert "Leave application cancelled successfully." in texts(response)


@pytest.mark.parametrize("status", ["Approved", "Rejected", "Cancelled"])
def test_cancel_non_pending_is_refused(employee_client, pending_application, status):
    pending_application.status = status
    pending_application.save()

    response = employee_client.get(reverse("cancel_leave", args=[pending_application.id]))

    pending_application.refresh_from_db()
    assert pending_application.status == status
    assert "Only pending leave applications can be cancelled." in texts(response)


def test_cancel_by_other_employee_is_404(other_employee_client, pending_application):
    response = other_employee_client.get(
        reverse("cancel_leave", args=[pending_application.id])
    )

    pending_application.refresh_from_db()
    assert response.status_code == 404
    assert pending_application.status == "Pending"


# ---------- Balance clamp and leave-type routing (custom mutants clamp_*) ----------

def test_approve_annual_longer_than_balance_clamps_to_zero(
    admin_client, employee, pending_application
):
    set_balance(employee, annual=1)
    admin_client.get(approve_url(pending_application))

    assert balance(employee).annual_leave == 0


def test_approve_sick_longer_than_balance_clamps_to_zero(admin_client, employee):
    set_balance(employee, sick=1)
    app = make_app(employee, "Sick Leave")
    admin_client.get(approve_url(app))

    assert balance(employee).sick_leave == 0


def test_approve_other_longer_than_balance_clamps_to_zero(admin_client, employee):
    set_balance(employee, other=1)
    app = make_app(employee, "Other Leave")
    admin_client.get(approve_url(app))

    assert balance(employee).other_leave == 0


@pytest.mark.parametrize(
    "type_name, expected",
    [
        ("Annual Leave", (17, 20, 20)),
        ("Sick Leave", (20, 17, 20)),
        ("Other Leave", (20, 20, 17)),
    ],
)
def test_approve_deducts_only_the_matching_balance(
    admin_client, employee, type_name, expected
):
    set_balance(employee)
    app = make_app(employee, type_name)
    admin_client.get(approve_url(app))

    b = balance(employee)
    assert (b.annual_leave, b.sick_leave, b.other_leave) == expected


# ---------- Approve: recorded side effects and guards ----------

def test_approve_records_approver_time_notification_and_email(
    admin_client, admin_user, employee, pending_application
):
    response = admin_client.get(approve_url(pending_application))

    pending_application.refresh_from_db()
    assert pending_application.status == "Approved"
    assert pending_application.approved_by == admin_user
    assert pending_application.approved_at is not None
    assert response.url == reverse("admin_view_leaves")
    assert "Leave application approved successfully." in texts(response)
    assert Notification.objects.get(user=employee).message == (
        "Your leave application for Annual Leave from 2026-12-01 to 2026-12-03 "
        "has been approved."
    )
    assert len(mail.outbox) == 1
    assert mail.outbox[0].subject == "Leave Application Approved"
    assert mail.outbox[0].to == [employee.email]
    assert "(3 day(s))" in mail.outbox[0].body


@pytest.mark.parametrize("status", ["Rejected", "Cancelled"])
def test_approve_non_pending_changes_nothing(
    admin_client, employee, pending_application, status
):
    set_balance(employee)
    pending_application.status = status
    pending_application.save()

    response = admin_client.get(approve_url(pending_application))

    pending_application.refresh_from_db()
    assert pending_application.status == status
    assert balance(employee).annual_leave == 20
    assert Notification.objects.count() == 0
    assert len(mail.outbox) == 0
    assert "This leave application has already been processed." in texts(response)


def test_approve_by_employee_is_404(employee_client, employee, pending_application):
    set_balance(employee)
    response = employee_client.get(approve_url(pending_application))

    pending_application.refresh_from_db()
    assert response.status_code == 404
    assert pending_application.status == "Pending"
    assert balance(employee).annual_leave == 20


# ---------- Reject: recorded side effects and guards ----------

def test_reject_records_rejecter_time_notification_and_email(
    admin_client, admin_user, employee, pending_application
):
    response = admin_client.post(
        reject_url(pending_application), {"rejection_reason": "Too busy"}
    )

    pending_application.refresh_from_db()
    assert pending_application.status == "Rejected"
    assert pending_application.rejected_by == admin_user
    assert pending_application.rejected_at is not None
    assert response.url == reverse("admin_view_leaves")
    assert "Leave application rejected." in texts(response)
    assert Notification.objects.get(user=employee).message == (
        "Your leave application for Annual Leave from 2026-12-01 to 2026-12-03 "
        "has been rejected."
    )
    assert len(mail.outbox) == 1
    assert mail.outbox[0].subject == "Leave Application Rejected"
    assert mail.outbox[0].to == [employee.email]
    assert "Reason: Too busy" in mail.outbox[0].body


def test_reject_by_get_is_refused(admin_client, pending_application):
    response = admin_client.get(reject_url(pending_application))

    pending_application.refresh_from_db()
    assert pending_application.status == "Pending"
    assert "Invalid request method." in texts(response)


@pytest.mark.parametrize("status", ["Approved", "Cancelled"])
def test_reject_non_pending_changes_nothing(admin_client, pending_application, status):
    pending_application.status = status
    pending_application.save()

    response = admin_client.post(
        reject_url(pending_application), {"rejection_reason": "Late"}
    )

    pending_application.refresh_from_db()
    assert pending_application.status == status
    assert pending_application.rejection_reason == ""
    assert Notification.objects.count() == 0
    assert "This leave application has already been processed." in texts(response)


def test_reject_by_employee_is_404(employee_client, pending_application):
    response = employee_client.post(
        reject_url(pending_application), {"rejection_reason": "No"}
    )

    pending_application.refresh_from_db()
    assert response.status_code == 404
    assert pending_application.status == "Pending"


# ---------- Apply: overlap check (custom mutants overlap_*) ----------

def apply(client, start, end, leave_type="Annual Leave"):
    return client.post(
        reverse("apply"),
        {"leave_type": leave_type, "startDate": start, "endDate": end, "message": "Trip"},
    )


def test_apply_success_saves_pending_application(employee_client, employee):
    response = apply(employee_client, "2026-12-10", "2026-12-12")

    app = LeaveApplication.objects.get(user=employee)
    assert response.url == reverse("home")
    assert app.status == "Pending"
    assert app.message == "Trip"
    assert str(app.start_date) == "2026-12-10"
    assert str(app.end_date) == "2026-12-12"
    assert app.leave_type.name == "Annual Leave"
    assert "Leave application submitted successfully." in texts(response)


@pytest.mark.parametrize("start", ["2026-12-01", "2026-12-02", "2026-12-03"])
def test_apply_starting_inside_pending_leave_is_refused(
    employee_client, employee, pending_application, start
):
    """Existing leave is 1 to 3 December: starts on its first, middle and LAST day overlap."""
    response = apply(employee_client, start, "2026-12-05")

    assert response.status_code == 200
    assert LeaveApplication.objects.filter(user=employee).count() == 1
    assert (
        "You already have a pending leave application that overlaps with these dates."
        in texts(response)
    )


@pytest.mark.parametrize("start", ["2026-11-30", "2026-12-04"])
def test_apply_starting_outside_pending_leave_is_accepted(
    employee_client, employee, pending_application, start
):
    response = apply(employee_client, start, "2026-12-06")

    assert response.url == reverse("home")
    assert LeaveApplication.objects.filter(user=employee).count() == 2


def test_apply_ignores_non_pending_leave(employee_client, employee, pending_application):
    pending_application.status = "Approved"
    pending_application.save()

    response = apply(employee_client, "2026-12-02", "2026-12-04")

    assert response.url == reverse("home")
    assert LeaveApplication.objects.filter(user=employee).count() == 2


def test_apply_ignores_other_users_leave(other_employee_client, pending_application):
    response = apply(other_employee_client, "2026-12-02", "2026-12-04")

    assert response.url == reverse("home")
    assert LeaveApplication.objects.filter(user__username="emp2").count() == 1


def test_apply_get_shows_form(employee_client):
    response = employee_client.get(reverse("apply"))

    assert response.status_code == 200
    assert "Annual Leave" in [t.name for t in response.context["leave_types"]]