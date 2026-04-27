from flask import Blueprint, Response, flash, redirect, render_template, request, session, url_for

from traptrack import constant
from traptrack.dao import data_manage_dao
from traptrack.user import login_required


admin_data_manage_bp = Blueprint("admin_data_manage", __name__)


def _is_admin():
    """Return True when the current session belongs to an admin user."""
    return session.get("role") == constant.UserRole.ADMIN.value



def _required_message(field_label: str):
    return f"{field_label} is required."


def _duplicate_message(item_label: str):
    return f"That {item_label} already exists. Please enter a different name."


def _save_error_message(item_label: str):
    return f"Unable to save the {item_label} right now. Please try again."


def _update_error_message(item_label: str):
    return f"Unable to update the {item_label}. Please try again."


def _add_success_message(item_label: str, name: str):
    return f"{item_label.capitalize()} '{name}' was added successfully."


def _update_success_message(item_label: str, name: str):
    return f"{item_label.capitalize()} was updated to '{name}' successfully."


def _retire_success_message(item_label: str):
    return f"The {item_label} was retired successfully."


def _activate_success_message(item_label: str):
    return f"The {item_label} was activated successfully."


def _list_endpoint(active_page: str):
    """Resolve the list endpoint name for a given admin data section."""
    endpoint_map = {
        "admin_species": "admin_data_manage.admin_species_list",
        "admin_catch_status": "admin_data_manage.admin_catch_status_list",
        "admin_bait_type": "admin_data_manage.admin_bait_type_list",
    }
    return endpoint_map[active_page]


def _redirect_to_list(active_page: str, page: int = 1):
    """Redirect back to the relevant paginated list page."""
    return redirect(url_for(_list_endpoint(active_page), page=page))


def _render_species_page(
    *,
    error=None,
    success=None,
    page=1,
    add_name="",
    edit_target_id=None,
    edit_name="",
    current_name="",
    open_add_modal=False,
):
    """Render the species management page with modal state and pagination context."""
    data_manage_dao.ensure_species_table()
    return render_template(
        "data_manage/admin_species.html",
        page_result=data_manage_dao.list_species_page(page=page, page_size=10),
        error=error,
        success=success,
        current_page=page,
        add_name=add_name,
        edit_target_id=edit_target_id,
        edit_name=edit_name,
        current_name=current_name,
        open_add_modal=open_add_modal,
    )


def _render_catch_status_page(
    *,
    error=None,
    success=None,
    page=1,
    add_name="",
    edit_target_id=None,
    edit_name="",
    current_name="",
    open_add_modal=False,
):
    """Render the catch status management page with modal state and pagination context."""
    data_manage_dao.ensure_catch_status_table()
    return render_template(
        "data_manage/admin_catch_status.html",
        page_result=data_manage_dao.list_catch_statuses_page(page=page, page_size=10),
        error=error,
        success=success,
        current_page=page,
        add_name=add_name,
        edit_target_id=edit_target_id,
        edit_name=edit_name,
        current_name=current_name,
        open_add_modal=open_add_modal,
    )


def _render_bait_type_page(
    *,
    error=None,
    success=None,
    page=1,
    add_name="",
    edit_target_id=None,
    edit_name="",
    current_name="",
    open_add_modal=False,
):
    """Render the bait type management page with modal state and pagination context."""
    data_manage_dao.ensure_bait_type_table()
    return render_template(
        "data_manage/admin_bait_type.html",
        page_result=data_manage_dao.list_bait_types_page(page=page, page_size=10),
        error=error,
        success=success,
        current_page=page,
        add_name=add_name,
        edit_target_id=edit_target_id,
        edit_name=edit_name,
        current_name=current_name,
        open_add_modal=open_add_modal,
    )


@admin_data_manage_bp.get("/admin/species")
def admin_species_list():
    """Display the paginated species list for admin data management."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403
    page = request.args.get("page", default=1, type=int)
    return _render_species_page(page=page)


@admin_data_manage_bp.post("/admin/species/add")
def admin_species_add():
    """Validate and create a new species record from the add modal form."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    page = request.form.get("page", default=1, type=int)
    species_name = (request.form.get("species_name") or "").strip()
    if not species_name:
        flash(_required_message("Species name"), "danger")
        return _render_species_page(
            page=page,
            add_name=species_name,
            open_add_modal=True,
        )

    if data_manage_dao.species_exists(species_name):
        flash(_duplicate_message("species type"), "danger")
        return _render_species_page(
            page=page,
            add_name=species_name,
            open_add_modal=True,
        )

    resp = data_manage_dao.add_species(species_name, session.get("user_id"))
    if not resp["success"]:
        flash(_save_error_message("species type"), "danger")
        return _render_species_page(
            page=page,
            add_name=species_name,
            open_add_modal=True,
        )

    flash(_add_success_message("species type", species_name), "success")
    return _redirect_to_list("admin_species", page)


@admin_data_manage_bp.post("/admin/species/<int:species_id>/edit")
def admin_species_edit(species_id):
    """Validate and update an existing species record."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    page = request.form.get("page", default=1, type=int)
    species_name = (request.form.get("species_name") or "").strip()
    species = data_manage_dao.get_species_by_id(species_id)
    current_name = species["species_name"] if species else ""
    if not species_name:
        flash(_required_message("Species name"), "danger")
        return _render_species_page(
            page=page,
            edit_target_id=species_id,
            edit_name=species_name,
            current_name=current_name,
        )

    if data_manage_dao.species_exists(species_name, exclude_id=species_id):
        flash(_duplicate_message("species type"), "danger")
        return _render_species_page(
            page=page,
            edit_target_id=species_id,
            edit_name=species_name,
            current_name=current_name,
        )

    ok = data_manage_dao.update_species(species_id, species_name)
    if not ok:
        flash(_update_error_message("species type"), "danger")
        return _render_species_page(
            page=page,
            edit_target_id=species_id,
            edit_name=species_name,
            current_name=current_name,
        )

    flash(_update_success_message("species type", species_name), "success")
    return _redirect_to_list("admin_species", page)


@admin_data_manage_bp.post("/admin/species/<int:species_id>/retire")
def admin_species_retire(species_id):
    """Retire a species so it no longer appears in active selection lists."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    ok = data_manage_dao.retire_species(species_id)
    flash(
        _retire_success_message("species type") if ok else _update_error_message("species type"),
        "success" if ok else "danger",
    )
    page = request.form.get("page", default=1, type=int)
    return _redirect_to_list("admin_species", page)


@admin_data_manage_bp.post("/admin/species/<int:species_id>/activate")
def admin_species_activate(species_id):
    """Reactivate a previously retired species."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    ok = data_manage_dao.activate_species(species_id)
    flash(
        _activate_success_message("species type") if ok else _update_error_message("species type"),
        "success" if ok else "danger",
    )
    page = request.form.get("page", default=1, type=int)
    return _redirect_to_list("admin_species", page)


@admin_data_manage_bp.get("/admin/catch-statuses")
def admin_catch_status_list():
    """Display the paginated catch status list for admin data management."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403
    page = request.args.get("page", default=1, type=int)
    return _render_catch_status_page(page=page)


@admin_data_manage_bp.post("/admin/catch-statuses/add")
def admin_catch_status_add():
    """Validate and create a new catch status record."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    page = request.form.get("page", default=1, type=int)
    status_name = (request.form.get("status_name") or "").strip()
    if not status_name:
        flash(_required_message("Status name"), "danger")
        return _render_catch_status_page(
            page=page,
            add_name=status_name,
            open_add_modal=True,
        )

    if data_manage_dao.catch_status_exists(status_name):
        flash(_duplicate_message("status"), "danger")
        return _render_catch_status_page(
            page=page,
            add_name=status_name,
            open_add_modal=True,
        )

    resp = data_manage_dao.add_catch_status(status_name, session.get("user_id"))
    if not resp["success"]:
        flash(_save_error_message("status"), "danger")
        return _render_catch_status_page(
            page=page,
            add_name=status_name,
            open_add_modal=True,
        )

    flash(_add_success_message("status", status_name), "success")
    return _redirect_to_list("admin_catch_status", page)


@admin_data_manage_bp.post("/admin/catch-statuses/<int:status_id>/edit")
def admin_catch_status_edit(status_id):
    """Validate and update an existing catch status record."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    page = request.form.get("page", default=1, type=int)
    status_name = (request.form.get("status_name") or "").strip()
    status = data_manage_dao.get_catch_status_by_id(status_id)
    current_name = status["status_name"] if status else ""
    if not status_name:
        flash(_required_message("Status name"), "danger")
        return _render_catch_status_page(
            page=page,
            edit_target_id=status_id,
            edit_name=status_name,
            current_name=current_name,
        )

    if data_manage_dao.catch_status_exists(status_name, exclude_id=status_id):
        flash(_duplicate_message("status"), "danger")
        return _render_catch_status_page(
            page=page,
            edit_target_id=status_id,
            edit_name=status_name,
            current_name=current_name,
        )

    ok = data_manage_dao.update_catch_status(status_id, status_name)
    if not ok:
        flash(_update_error_message("status"), "danger")
        return _render_catch_status_page(
            page=page,
            edit_target_id=status_id,
            edit_name=status_name,
            current_name=current_name,
        )

    flash(_update_success_message("status", status_name), "success")
    return _redirect_to_list("admin_catch_status", page)


@admin_data_manage_bp.post("/admin/catch-statuses/<int:status_id>/retire")
def admin_catch_status_retire(status_id):
    """Retire a catch status so it is hidden from active input lists."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    ok = data_manage_dao.retire_catch_status(status_id)
    flash(
        _retire_success_message("status") if ok else _update_error_message("status"),
        "success" if ok else "danger",
    )
    page = request.form.get("page", default=1, type=int)
    return _redirect_to_list("admin_catch_status", page)


@admin_data_manage_bp.post("/admin/catch-statuses/<int:status_id>/activate")
def admin_catch_status_activate(status_id):
    """Reactivate a previously retired catch status."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    ok = data_manage_dao.activate_catch_status(status_id)
    flash(
        _activate_success_message("status") if ok else _update_error_message("status"),
        "success" if ok else "danger",
    )
    page = request.form.get("page", default=1, type=int)
    return _redirect_to_list("admin_catch_status", page)


@admin_data_manage_bp.get("/admin/bait-types")
def admin_bait_type_list():
    """Display the paginated bait type list for admin data management."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403
    page = request.args.get("page", default=1, type=int)
    return _render_bait_type_page(page=page)


@admin_data_manage_bp.post("/admin/bait-types/add")
def admin_bait_type_add():
    """Validate and create a new bait type record."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    page = request.form.get("page", default=1, type=int)
    bait_name = (request.form.get("bait_name") or "").strip()
    if not bait_name:
        flash(_required_message("Bait type name"), "danger")
        return _render_bait_type_page(
            page=page,
            add_name=bait_name,
            open_add_modal=True,
        )

    if data_manage_dao.bait_type_exists(bait_name):
        flash(_duplicate_message("bait type"), "danger")
        return _render_bait_type_page(
            page=page,
            add_name=bait_name,
            open_add_modal=True,
        )

    resp = data_manage_dao.add_bait_type(bait_name, session.get("user_id"))
    if not resp["success"]:
        flash(_save_error_message("bait type"), "danger")
        return _render_bait_type_page(
            page=page,
            add_name=bait_name,
            open_add_modal=True,
        )

    flash(_add_success_message("bait type", bait_name), "success")
    return _redirect_to_list("admin_bait_type", page)


@admin_data_manage_bp.post("/admin/bait-types/<int:bait_id>/edit")
def admin_bait_type_edit(bait_id):
    """Validate and update an existing bait type record."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    page = request.form.get("page", default=1, type=int)
    bait_name = (request.form.get("bait_name") or "").strip()
    bait = data_manage_dao.get_bait_type_by_id(bait_id)
    current_name = bait["bait_name"] if bait else ""
    if not bait_name:
        flash(_required_message("Bait type name"), "danger")
        return _render_bait_type_page(
            page=page,
            edit_target_id=bait_id,
            edit_name=bait_name,
            current_name=current_name,
        )

    if data_manage_dao.bait_type_exists(bait_name, exclude_id=bait_id):
        flash(_duplicate_message("bait type"), "danger")
        return _render_bait_type_page(
            page=page,
            edit_target_id=bait_id,
            edit_name=bait_name,
            current_name=current_name,
        )

    ok = data_manage_dao.update_bait_type(bait_id, bait_name)
    if not ok:
        flash(_update_error_message("bait type"), "danger")
        return _render_bait_type_page(
            page=page,
            edit_target_id=bait_id,
            edit_name=bait_name,
            current_name=current_name,
        )

    flash(_update_success_message("bait type", bait_name), "success")
    return _redirect_to_list("admin_bait_type", page)


@admin_data_manage_bp.post("/admin/bait-types/<int:bait_id>/retire")
def admin_bait_type_retire(bait_id):
    """Retire a bait type so it is hidden from active input lists."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    ok = data_manage_dao.retire_bait_type(bait_id)
    flash(
        _retire_success_message("bait type") if ok else _update_error_message("bait type"),
        "success" if ok else "danger",
    )
    page = request.form.get("page", default=1, type=int)
    return _redirect_to_list("admin_bait_type", page)


@admin_data_manage_bp.post("/admin/bait-types/<int:bait_id>/activate")
def admin_bait_type_activate(bait_id):
    """Reactivate a previously retired bait type."""
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    ok = data_manage_dao.activate_bait_type(bait_id)
    flash(
        _activate_success_message("bait type") if ok else _update_error_message("bait type"),
        "success" if ok else "danger",
    )
    page = request.form.get("page", default=1, type=int)
    return _redirect_to_list("admin_bait_type", page)
 
# download trap catches csv file
@admin_data_manage_bp.get("/admin/lines/<int:line_id>/trap-catches.csv")
@login_required
def download_line_trap_catches_csv(line_id):
    """Download all trap catch records linked to one line as a CSV file."""
    line_name = data_manage_dao.get_line_name(line_id) or f"line_{line_id}"
    safe_line_name = line_name.strip().replace(" ", "_")
    csv_text = data_manage_dao.build_trap_catch_csv_text(line_id)

    return Response(
        csv_text,
        mimetype="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{safe_line_name}_trap_catches.csv"'
        },
    )
