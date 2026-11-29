"""Direct-call tests for views that no URL routes to (dead code finding).

admin_analytics and manage_leave_types are defined in users/views.py but
leave_management_system/urls.py and users/urls.py never route to them, so
the test client cannot reach them. RequestFactory builds a request by hand
and the view function is called directly.
"""
from unittest.mock import patch

import pytest
from django.contrib.messages.storage.fallback import FallbackStorage
from django.http import Http404
from django.test import RequestFactory

from users import views
from users.models import LeaveApplication, LeaveType


def make_request(method, user, data=None):
    """Build a request with the user, a session and message storage attached."""
    factory = RequestFactory()
    request = factory.post("/x/", data) if method == "POST" else factory.get("/x/")
    request.user = user
    request.session = {}
    request._messages = FallbackStorage(request)
    return request


# ---- admin_analytics ----

def test_analytics_denied_for_employee(employee):
    with pytest.raises(Http404):
        views.admin_analytics(make_request("GET", employee))


def analytics_context(user):
    """Call the view with render replaced, so the numbers it computes can be read."""
    with patch("users.views.render") as fake_render:
        views.admin_analytics(make_request("GET", user))
    return fake_render.call_args.args[2]


def test_analytics_empty_database_gives_zero_rates(admin_user):
    context = analytics_context(admin_user)

    assert context["total"] == 0
    assert context["approval_rate"] == 0
    assert context["rejection_rate"] == 0


def test_analytics_counts_applications_by_status(admin_user, pending_application):
    context = analytics_context(admin_user)

    assert context["total"] == 1
    assert context["pending"] == 1
    assert context["approved"] == 0
    assert context["approval_rate"] == 0.0


def test_analytics_approval_rate_is_percentage_of_total(admin_user, pending_application):
    LeaveApplication.objects.filter(id=pending_application.id).update(status="Approved")

    context = analytics_context(admin_user)

    assert context["approved"] == 1
    assert context["approval_rate"] == 100.0


def test_analytics_page_renders_for_admin(admin_user):
    response = views.admin_analytics(make_request("GET", admin_user))

    assert response.status_code == 200


# ---- manage_leave_types ----

def test_leave_types_denied_for_employee(employee):
    with pytest.raises(Http404):
        views.manage_leave_types(make_request("GET", employee))


def test_leave_types_get_lists_types(admin_user, leave_types):
    response = views.manage_leave_types(make_request("GET", admin_user))

    assert response.status_code == 200


def test_leave_types_add_new_name(admin_user, leave_types):
    request = make_request("POST", admin_user, {"action": "add", "name": "Study Leave"})

    views.manage_leave_types(request)

    assert LeaveType.objects.filter(name="Study Leave").exists()


def test_leave_types_add_duplicate_name_is_refused(admin_user, leave_types):
    before = LeaveType.objects.count()
    request = make_request("POST", admin_user, {"action": "add", "name": "annual leave"})

    views.manage_leave_types(request)

    assert LeaveType.objects.count() == before


def test_leave_types_add_blank_name_is_refused(admin_user, leave_types):
    before = LeaveType.objects.count()
    request = make_request("POST", admin_user, {"action": "add", "name": "   "})

    views.manage_leave_types(request)

    assert LeaveType.objects.count() == before


def test_leave_types_delete(admin_user, leave_types):
    target = LeaveType.objects.get(name="Other Leave")
    request = make_request("POST", admin_user,
                           {"action": "delete", "leave_type_id": target.id})

    views.manage_leave_types(request)

    assert not LeaveType.objects.filter(id=target.id).exists()


def test_leave_types_edit_renames(admin_user, leave_types):
    target = LeaveType.objects.get(name="Other Leave")
    request = make_request("POST", admin_user,
                           {"action": "edit", "leave_type_id": target.id,
                            "new_name": "Casual Leave"})

    views.manage_leave_types(request)

    target.refresh_from_db()
    assert target.name == "Casual Leave"


def test_leave_types_unknown_action_changes_nothing(admin_user, leave_types):
    before = list(LeaveType.objects.values_list("name", flat=True))
    request = make_request("POST", admin_user, {"action": "unknown"})

    views.manage_leave_types(request)

    assert list(LeaveType.objects.values_list("name", flat=True)) == before
