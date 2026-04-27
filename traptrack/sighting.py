from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from .user import login_required, role_required
from traptrack import constant
from traptrack.dao import sighting_dao

sighting_bp = Blueprint("sighting", __name__)


# Sighting add page route – operators only
@sighting_bp.get("/sighting/add")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def sighting_add():
    operator_id = session["user_id"]
    lines = sighting_dao.get_lines_for_operator(operator_id)
    if not lines:
        flash("You have no active lines assigned. Please contact an administrator before adding observations.", "warning")
        return redirect(url_for("sighting.sighting_list"))
    now = datetime.now().strftime("%Y-%m-%dT%H:%M")
    return render_template(
        "sighting/add.html",
        observation_types=sighting_dao.get_active_observation_types(),
        species=sighting_dao.get_all_species(),
        lines=lines,
        error=None,
        now=now,
        active_page="sightings",
    )


# Sighting add form submit – validate input and create record
@sighting_bp.post("/sighting/add")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def sighting_add_submit():
    operator_id = session["user_id"]

    date_observed = request.form.get("date_observed", "").strip()
    observation_id = request.form.get("observation_id", "").strip()
    line_id = request.form.get("line_id", "").strip() or None
    notes = request.form.get("notes", "").strip() or None
    species_id = request.form.get("species_id", "").strip() or None
    count_raw = request.form.get("count", "1").strip()

    error = None

    if not all([date_observed, observation_id]):
        error = "Please fill in all required fields: Date/Time and Observation Type."

    if not error:
        try:
            if datetime.strptime(date_observed, "%Y-%m-%dT%H:%M") > datetime.now():
                error = "Date observed cannot be in the future."
        except ValueError:
            error = "Invalid date/time format."

    if not error and not line_id:
        error = "Please select a line for this observation."

    if not error and line_id:
        line_active = sighting_dao.get_line_active_status(int(line_id))
        if line_active is False:
            error = "This line has been retired and cannot accept new observations."

    count = 0
    if not error:
        try:
            count = int(count_raw)
            if species_id and count < 1:
                error = "Count must be at least 1 when a species is selected."
            elif not species_id:
                count = 0
        except ValueError:
            error = "Count must be a valid whole number."

    if error:
        now = datetime.now().strftime("%Y-%m-%dT%H:%M")
        return render_template(
            "sighting/add.html",
            observation_types=sighting_dao.get_active_observation_types(),
            species=sighting_dao.get_all_species(),
            lines=sighting_dao.get_lines_for_operator(operator_id),
            error=error,
            now=now,
            active_page="sightings",
        )

    sighting_dao.create_sighting(
        operator_id=operator_id,
        date_observed=date_observed,
        observation_id=int(observation_id),
        line_id=int(line_id) if line_id else None,
        species_id=int(species_id) if species_id else None,
        count=count,
        latitude=None,
        longitude=None,
        notes=notes,
    )

    flash("Observation saved successfully.", "success")
    return redirect(url_for("sighting.sighting_list"))


# Sighting detail page – all logged-in users
@sighting_bp.get("/sighting/<int:sighting_id>")
@login_required
def sighting_detail(sighting_id):
    record = sighting_dao.get_sighting_by_id(sighting_id)
    return render_template("sighting/detail.html", record=record, active_page="sightings")


def _can_edit(record):
    if session.get("role") != "Operator" or record["operator_id"] != session.get("user_id"):
        return False
    # line_active is None when no line was selected, which is still editable
    if record.get("line_active") is False:
        return False
    return True


# Sighting edit page – only the owning operator on an active line
@sighting_bp.get("/sighting/<int:sighting_id>/edit")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def sighting_edit(sighting_id):
    record = sighting_dao.get_sighting_by_id(sighting_id)
    if not record or not _can_edit(record):
        flash("This record cannot be edited because the line is no longer active.", "warning")
        return redirect(url_for("sighting.sighting_list"))

    operator_id = session["user_id"]
    from_page = request.args.get("from", "list")
    now = record["date_observed"].strftime("%Y-%m-%dT%H:%M")
    max_now = datetime.now().strftime("%Y-%m-%dT%H:%M")
    return render_template(
        "sighting/edit.html",
        record=record,
        observation_types=sighting_dao.get_observation_types_for_edit(record["observation_id"]),
        species=sighting_dao.get_species_for_edit(record["species_id"]),
        lines=sighting_dao.get_lines_for_operator(operator_id),
        error=None,
        now=now,
        max_now=max_now,
        from_page=from_page,
        active_page="sightings",
    )


# Sighting edit form submit – validate and update if changed
@sighting_bp.post("/sighting/<int:sighting_id>/edit")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def sighting_edit_submit(sighting_id):
    record = sighting_dao.get_sighting_by_id(sighting_id)
    if not record or not _can_edit(record):
        return redirect(url_for("sighting.sighting_list"))

    operator_id = session["user_id"]
    date_observed = request.form.get("date_observed", "").strip()
    observation_id = request.form.get("observation_id", "").strip()
    line_id = request.form.get("line_id", "").strip() or None
    notes = request.form.get("notes", "").strip() or None
    species_id = request.form.get("species_id", "").strip() or None
    count_raw = request.form.get("count", "1").strip()

    error = None
    if not all([date_observed, observation_id]):
        error = "Please fill in all required fields: Date/Time and Observation Type."

    if not error:
        try:
            if datetime.strptime(date_observed, "%Y-%m-%dT%H:%M") > datetime.now():
                error = "Date observed cannot be in the future."
        except ValueError:
            error = "Invalid date/time format."

    if not error and line_id:
        line_active = sighting_dao.get_line_active_status(int(line_id))
        if line_active is False:
            error = "This line has been retired and cannot accept new observations."

    count = 0
    if not error:
        try:
            count = int(count_raw)
            if species_id and count < 1:
                error = "Count must be at least 1 when a species is selected."
            elif not species_id:
                count = 0
        except ValueError:
            error = "Count must be a valid whole number."

    from_page = request.form.get("from_page", "list")

    if error:
        now = record["date_observed"].strftime("%Y-%m-%dT%H:%M")
        max_now = datetime.now().strftime("%Y-%m-%dT%H:%M")
        return render_template(
            "sighting/edit.html",
            record=record,
            observation_types=sighting_dao.get_observation_types_for_edit(record["observation_id"]),
            species=sighting_dao.get_species_for_edit(record["species_id"]),
            lines=sighting_dao.get_lines_for_operator(operator_id),
            error=error,
            now=now,
            max_now=max_now,
            from_page=from_page,
            active_page="sightings",
        )

    new_line_id = int(line_id) if line_id else None
    new_species_id = int(species_id) if species_id else None
    existing_date = record["date_observed"].strftime("%Y-%m-%dT%H:%M")
    changed = (
        date_observed != existing_date
        or int(observation_id) != record["observation_id"]
        or new_line_id != record["line_id"]
        or new_species_id != record["species_id"]
        or count != record["count"]
        or notes != record["notes"]
    )

    if not changed:
        flash("No changes were made.", "info")
        if from_page == "detail":
            return redirect(url_for("sighting.sighting_detail", sighting_id=sighting_id))
        return redirect(url_for("sighting.sighting_list"))

    sighting_dao.update_sighting(
        sighting_id=sighting_id,
        date_observed=date_observed,
        observation_id=int(observation_id),
        line_id=new_line_id,
        species_id=new_species_id,
        count=count,
        notes=notes,
        updated_by=session["user_id"],
    )

    flash("Observation updated successfully.", "success")
    if from_page == "detail":
        return redirect(url_for("sighting.sighting_detail", sighting_id=sighting_id))
    return redirect(url_for("sighting.sighting_list"))


# Sighting list page with filters and pagination
@sighting_bp.get("/sighting")
@login_required
def sighting_list():
    role = session.get("role")
    user_id = session.get("user_id")

    line_id = request.args.get("line_id") or None
    observation_id = request.args.get("observation_id") or None
    date_from = request.args.get("date_from") or None
    date_to = request.args.get("date_to") or None
    operator_id = request.args.get("operator_id") or None
    page = int(request.args.get("page", 1))

    page_result = sighting_dao.list_sightings(
        operator_id=int(operator_id) if operator_id else None,
        line_id=int(line_id) if line_id else None,
        observation_id=int(observation_id) if observation_id else None,
        date_from=date_from,
        date_to=date_to,
        page=page,
    )

    from traptrack.dao import catch_dao
    lines = catch_dao.get_all_lines()

    return render_template(
        "sighting/list.html",
        page_result=page_result,
        lines=lines,
        observation_types=sighting_dao.get_observation_types(),
        operators=sighting_dao.get_all_operators(),
        line_id=line_id or "",
        observation_id=observation_id or "",
        date_from=date_from or "",
        date_to=date_to or "",
        operator_id=operator_id or "",
        active_page="sightings",
    )
