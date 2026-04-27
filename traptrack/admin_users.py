from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from traptrack.dao import user_dao, line_dao, catch_dao, sighting_dao
from . import constant

"""
Admin routes for user management in the Flask web application.
"""

admin_users_bp = Blueprint("admin_users", __name__)


def _is_admin():
    return session.get("role") == constant.UserRole.ADMIN.value


def _build_admin_users_list_url():
    """
    Preserve current filter and page params when redirecting back to the user list.
    """
    q = (request.values.get("q") or "").strip()
    role = (request.values.get("role") or "").strip()
    status = (request.values.get("status_filter") or "").strip()
    page = request.values.get("page", default=1, type=int)

    return url_for(
        "admin_users.admin_users_list",
        q=q,
        role=role,
        status=status,
        page=page,
    )


@admin_users_bp.get("/admin/users")
def admin_users_list():
    if not _is_admin():
        return redirect(url_for("access_denied"))

    q = (request.args.get("q") or "").strip() or None
    role = (request.args.get("role") or "").strip() or None
    status = (request.args.get("status") or "").strip() or None
    page = request.args.get("page", default=1, type=int)

    active = None
    if status == "active":
        active = True
    elif status == "inactive":
        active = False

    page_result = user_dao.list_users_page(
        q=q,
        role=role,
        active=active,
        page=page,
        page_size=10
    )

    return render_template(
        "user/admin_users.html",
        page_result=page_result,
        q=q or "",
        role_filter=role or "",
        status_filter=status or "",
        current_user_id=session.get("user_id"),
    )


@admin_users_bp.route("/users/<int:user_id>/profile")
def admin_user_profile(user_id):
    if not _is_admin():
        return redirect(url_for("access_denied"))

    user = user_dao.get_user_by_id(user_id)
    if not user:
        flash("User not found.", "warning")
        return redirect(url_for("admin_users.admin_users_list"))

    assigned_lines = []
    recent_catch_activity = []
    recent_sighting_activity = []

    if user["role"] == "Operator":
        assigned_lines = line_dao.list_line_assignments_for_operator(user_id)
        recent_catch_activity = catch_dao.get_recent_catch_activity_by_operator_id(user_id)
        recent_sighting_activity = sighting_dao.get_recent_sighting_activity_by_operator_id(user_id)

    return render_template(
        "user/admin_user_profile.html",
        user=user,
        assigned_lines=assigned_lines,
        recent_catch_activity=recent_catch_activity,
        recent_sighting_activity=recent_sighting_activity,
        current_user_id=session.get("user_id"),
        roles=[
            constant.UserRole.OBSERVER.value,
            constant.UserRole.OPERATOR.value,
            constant.UserRole.ADMIN.value,
        ],
    )


@admin_users_bp.post("/admin/users/<int:user_id>/status")
def admin_change_user_status(user_id):
    if not _is_admin():
        return redirect(url_for("access_denied"))

    redirect_url = _build_admin_users_list_url()
    new_status = request.values.get("status")

    if new_status not in (constant.UserActive.ACTIVE, constant.UserActive.INACTIVE):
        flash("Invalid status.", "danger")
        return redirect(redirect_url)

    new_active = True if new_status == constant.UserActive.ACTIVE else False

    current_user_id = session.get("user_id")
    if current_user_id == user_id and new_active is False:
        flash("You cannot deactivate your own account.", "warning")
        return redirect(redirect_url)

    result = user_dao.update_user_status(user_id, new_active)

    if result["success"]:
        flash(result["reason"], "success")
    else:
        flash(result["reason"], "danger")

    return redirect(redirect_url)


@admin_users_bp.post("/admin/users/<int:user_id>/role")
def admin_change_user_role(user_id):
    if not _is_admin():
        return redirect(url_for("access_denied"))

    user = user_dao.get_user_by_id(user_id)
    if not user:
        flash("User not found.", "warning")
        return redirect(url_for("admin_users.admin_users_list"))

    current_user_id = session.get("user_id")
    if current_user_id == user_id:
        flash("You cannot change your own role.", "warning")
        return redirect(url_for("admin_users.admin_user_profile", user_id=user_id))

    new_role = (request.form.get("role") or "").strip()
    allowed_roles = (
        constant.UserRole.OBSERVER.value,
        constant.UserRole.OPERATOR.value,
        constant.UserRole.ADMIN.value,
    )

    if new_role not in allowed_roles:
        flash("Invalid role selected.", "danger")
        return redirect(url_for("admin_users.admin_user_profile", user_id=user_id))

    ok = user_dao.update_user_role(user_id, new_role)

    if ok:
        flash("User role updated successfully.", "success")
    else:
        flash("Failed to update user role.", "danger")

    return redirect(url_for("admin_users.admin_user_profile", user_id=user_id))