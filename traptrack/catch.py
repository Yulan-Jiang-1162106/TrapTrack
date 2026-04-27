import json
from datetime import datetime
from flask import (
    Blueprint,
    Response,
    render_template,
    request,
    redirect,
    url_for,
    session,
    jsonify,
    flash,
)
from .user import login_required, role_required
from traptrack import constant
from traptrack.dao import catch_dao, data_manage_dao

# species_id for "None" (no catch) from the Species table
_NONE_SPECIES_ID = 11
# bait_id for "None" (not rebaited) from the Bait_Type table
_NONE_BAIT_ID = 25

catch_bp = Blueprint("catch", __name__)


# catch add page route and logic
@catch_bp.get("/catch/add")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def catch_add():
    # Operator just see their own lines
    operator_id = session["user_id"]
    lines = catch_dao.get_lines_for_operator(operator_id)
    if not lines:
        flash("You have no active lines assigned. Please contact an administrator before adding catch records.", "warning")
        return redirect(url_for("catch.catch_list"))
    species = catch_dao.get_active_species()
    statuses = catch_dao.get_all_statuses()
    baits = catch_dao.get_all_bait_types()
    conditions = catch_dao.get_all_conditions()
    # AC5: pre-fill date_checked with current server time
    now = datetime.now().strftime("%Y-%m-%dT%H:%M")
    return render_template(
        "catch/add.html",
        lines=lines,
        species=species,
        statuses=statuses,
        baits=baits,
        conditions=conditions,
        error=None,
        now=now,
        none_species_id=_NONE_SPECIES_ID,
        selected_line_id="",
        selected_trap_id="",
        active_page="records",
    )


# API Endpoint to get all traps for a line
@catch_bp.get("/api/traps")
@login_required
def api_traps():
    line_id = request.args.get("line_id")
    traps = catch_dao.get_traps_by_line(line_id)

    # Return a list of trap_id and trap_code pairs as JSON
    return jsonify(
        [{"trap_id": t["trap_id"], "trap_code": f"{t['trap_code']} ({t['trap_name']})"} for t in traps]
    )


# catch add submit route and logic
@catch_bp.post("/catch/add")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def catch_add_submit():
    operator_id = session["user_id"]

    # Get form data
    trap_id = request.form.get("trap_id", "").strip()
    date_checked = request.form.get("date_checked", "").strip()
    species_id = request.form.get("species_id", "").strip()
    sex = request.form.get("sex", "") or None
    maturity = request.form.get("maturity", "") or None
    status_id = request.form.get("status_id", "").strip()
    rebaited = request.form.get("rebaited", "").strip()
    bait_id = request.form.get("bait_id", "").strip()
    condition_id = request.form.get("condition_id", "").strip()
    strikes_raw = request.form.get("strikes", "").strip()
    notes = request.form.get("notes", "") or None

    error = None
    strikes = 0
    species_id_int = _NONE_SPECIES_ID
    bait_id_int = _NONE_BAIT_ID

    # AC6: validate all required fields including strikes and rebaited
    if not all([trap_id, date_checked, status_id, rebaited, condition_id, strikes_raw]):
        error = "Please fill in all required fields."

    if not error:
        try:
            if datetime.strptime(date_checked, "%Y-%m-%dT%H:%M") > datetime.now():
                error = "Date checked cannot be in the future."
        except ValueError:
            error = "Invalid date/time format."

    if not error and trap_id:
        trap_line = catch_dao.get_trap_and_line_active(int(trap_id))
        if not trap_line:
            error = "Selected trap not found."
        elif not trap_line["line_active"]:
            error = "This line has been retired and cannot accept new records."
        elif not trap_line["trap_active"]:
            error = "This trap has been retired and cannot accept new records."

    # AC7: validate strikes is a non-negative integer
    if not error:
        try:
            strikes = int(strikes_raw)
        except ValueError:
            error = "Strikes must be a valid whole number."

    if not error and strikes < 0:
        error = "Strikes must be 0 or greater."

    # AC8: if something was caught (strikes > 0), species must be selected and cannot be "None"
    if not error and strikes > 0:
        if not species_id or int(species_id) == _NONE_SPECIES_ID:
            error = "Please select a species when strikes is greater than 0."

    # AC9: if nothing was caught (strikes == 0), force species to None and clear sex/maturity
    if not error:
        if strikes == 0:
            species_id_int = _NONE_SPECIES_ID
            sex = None
            maturity = None
        else:
            species_id_int = int(species_id)

    # rebaited = No → force bait to None; rebaited = Yes → use selected bait
    if not error:
        if rebaited == "false":
            bait_id_int = _NONE_BAIT_ID
        else:
            bait_id_int = int(bait_id) if bait_id else _NONE_BAIT_ID

    if error:
        lines = catch_dao.get_lines_for_operator(operator_id)
        now = datetime.now().strftime("%Y-%m-%dT%H:%M")
        return render_template(
            "catch/add.html",
            lines=lines,
            species=catch_dao.get_active_species(),
            statuses=catch_dao.get_all_statuses(),
            baits=catch_dao.get_all_bait_types(),
            conditions=catch_dao.get_all_conditions(),
            error=error,
            now=now,
            none_species_id=_NONE_SPECIES_ID,
            selected_line_id=request.form.get("line_id", ""),
            selected_trap_id=trap_id,
        )

    # Create the catch record in the database using the DAO method
    catch_dao.create_catch_record(
        trap_id=int(trap_id),
        date_checked=date_checked,
        operator_id=operator_id,
        species_id=species_id_int,
        sex=sex,
        maturity=maturity,
        status_id=int(status_id),
        rebaited=rebaited,
        bait_id=bait_id_int,
        condition_id=int(condition_id),
        strikes=strikes,
        notes=notes,
    )

    flash("Catch record added successfully.", "success")
    return redirect(url_for("catch.catch_list"))


@catch_bp.get("/catch")
@login_required
def catch_list():
    line_id = request.args.get("line_id") or None
    trap_code = request.args.get("trap_code") or None
    species_id = request.args.get("species_id") or None
    status_id = request.args.get("status_id") or None
    operator_id = request.args.get("operator_id") or None
    date_from = request.args.get("date_from") or None
    date_to = request.args.get("date_to") or None
    page = int(request.args.get("page", 1))

    page_result = catch_dao.list_catch_records_page(
        line_id=int(line_id) if line_id else None,
        trap_code=trap_code,
        species_id=int(species_id) if species_id else None,
        status_id=int(status_id) if status_id else None,
        operator_id=int(operator_id) if operator_id else None,
        date_from=date_from,
        date_to=date_to,
        page=page,
    )

    return render_template(
        "catch/list.html",
        page_result=page_result,
        lines=catch_dao.get_all_lines(),
        species=catch_dao.get_all_species(),
        statuses=catch_dao.get_all_statuses(),
        operators=catch_dao.get_all_operators(),
        line_id=line_id or "",
        trap_code=trap_code or "",
        species_id=species_id or "",
        status_id=status_id or "",
        operator_id=operator_id or "",
        date_from=date_from or "",
        date_to=date_to or "",
        active_page="records",
    )


@catch_bp.post("/catch/download-csv")
@login_required
def catch_download_csv():
    line_id = request.form.get("line_id") or None
    trap_code = request.form.get("trap_code") or None
    species_id = request.form.get("species_id") or None
    status_id = request.form.get("status_id") or None
    operator_id = request.form.get("operator_id") or None
    date_from = request.form.get("date_from") or None
    date_to = request.form.get("date_to") or None

    csv_text = data_manage_dao.build_trap_catch_csv_text_by_filters(
        line_id=int(line_id) if line_id else None,
        trap_code=trap_code,
        species_id=int(species_id) if species_id else None,
        status_id=int(status_id) if status_id else None,
        operator_id=int(operator_id) if operator_id else None,
        date_from=date_from,
        date_to=date_to,
    )
    filename_prefix = "filtered_trap_catches"

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    return Response(
        csv_text,
        mimetype="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{filename_prefix}_{timestamp}.csv"'
        },
    )


@catch_bp.get("/catch/graphs")
@login_required
def catch_graphs():
    # --- filter params from query string ---
    line_id = request.args.get("line_id") or None
    date_from = request.args.get("date_from") or None
    date_to = request.args.get("date_to") or None
    line_id_int = int(line_id) if line_id else None

    catches_by_species = catch_dao.get_chart_catches_by_species(
        line_id_int, date_from, date_to
    )
    catches_by_line = catch_dao.get_chart_catches_by_line(date_from, date_to)
    catches_by_month = catch_dao.get_chart_catches_by_month(
        line_id_int, date_from, date_to
    )
    # Granularity decision (filter range takes priority over data sparsity):
    # - Has filter: use span to decide (≤35 days → daily, else → monthly)
    # - No filter: check actual data months (≤1 month → daily, else → monthly)
    from datetime import datetime as _dt
    _today = _dt.today()
    if date_from or date_to:
        try:
            _start = _dt.strptime(date_from, "%Y-%m-%d") if date_from else _today
            _end   = _dt.strptime(date_to,   "%Y-%m-%d") if date_to   else _today
            use_daily = (_end - _start).days <= 35
        except ValueError:
            use_daily = False
    else:
        unique_months = {r["month"] for r in catches_by_month} if catches_by_month else set()
        use_daily = len(unique_months) <= 1

    if use_daily:
        catches_by_trend = catch_dao.get_chart_catches_by_day(line_id_int, date_from, date_to)
        trend_granularity = "daily"
    else:
        catches_by_trend = catches_by_month
        trend_granularity = "monthly"

    status_distribution = catch_dao.get_chart_status_distribution(
        line_id_int, date_from, date_to
    )
    summary = catch_dao.get_chart_summary_stats(line_id_int, date_from, date_to)

    # Build stacked bar: species breakdown per line
    raw_stacked = catch_dao.get_chart_species_by_line(date_from, date_to)
    stacked_lines, stacked_species = [], []
    for row in raw_stacked:
        if row["line_name"] not in stacked_lines:
            stacked_lines.append(row["line_name"])
        if row["species_name"] not in stacked_species:
            stacked_species.append(row["species_name"])

    lookup = {(r["line_name"], r["species_name"]): r["total"] for r in raw_stacked}
    sp_colors = [
        "#2e5d50",
        "#8b7568",
        "#5b8dd9",
        "#7b5ea7",
        "#d4a017",
        "#c94f7c",
        "#2b9e6e",
        "#d63031",
        "#6c5ce7",
        "#00b894",
    ]
    stacked_datasets = [
        {
            "label": sp,
            "data": [lookup.get((ln, sp), 0) for ln in stacked_lines],
            "backgroundColor": sp_colors[i % len(sp_colors)],
            "borderRadius": 4,
        }
        for i, sp in enumerate(stacked_species)
    ]

    # Resolve filter line name for display
    all_lines = catch_dao.get_all_lines()
    filter_line_name = ""
    if line_id_int:
        for ln in all_lines:
            if ln["line_id"] == line_id_int:
                filter_line_name = ln["line_name"]
                break

    return render_template(
        "catch/graphs.html",
        catches_by_species=catches_by_species,
        catches_by_line=catches_by_line,
        catches_by_month=catches_by_month,
        catches_by_trend=catches_by_trend,
        trend_granularity=trend_granularity,
        status_distribution=status_distribution,
        summary=summary,
        stacked_lines_json=json.dumps(stacked_lines),
        stacked_datasets_json=json.dumps(stacked_datasets),
        stacked_has_data=bool(stacked_lines),
        all_lines=all_lines,
        filter_line_id=line_id or "",
        filter_line_name=filter_line_name,
        filter_date_from=date_from or "",
        filter_date_to=date_to or "",
        active_page="graphs",
    )


@catch_bp.get("/catch/<int:catch_id>")
@login_required
def catch_detail(catch_id):
    record = catch_dao.get_catch_by_id(catch_id)
    if not record:
        return render_template("catch/detail.html", record=None, active_page="records")
    return render_template("catch/detail.html", record=record, active_page="records")


def _can_edit(record):
    """Return True if the current user may edit this record."""
    user_id = session.get("user_id")
    if session.get("role") != "Operator" or record["operator_id"] != user_id:
        return False
    if not record.get("trap_active") or not record.get("line_active"):
        return False
    return True


@catch_bp.get("/catch/<int:catch_id>/edit")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def catch_edit(catch_id):
    record = catch_dao.get_catch_by_id(catch_id)
    if not record or not _can_edit(record):
        flash("This record cannot be edited because the trap or line is no longer active.", "warning")
        return redirect(url_for("catch.catch_list"))

    from_page = request.args.get("from", "list")
    now = record["date_checked"].strftime("%Y-%m-%dT%H:%M")
    max_now = datetime.now().strftime("%Y-%m-%dT%H:%M")
    return render_template(
        "catch/edit.html",
        record=record,
        species=catch_dao.get_species_for_edit(record["species_id"]),
        statuses=catch_dao.get_statuses_for_edit(record["status_id"]),
        baits=catch_dao.get_bait_types_for_edit(record["bait_id"]),
        conditions=catch_dao.get_conditions_for_edit(record["condition_id"]),
        error=None,
        none_species_id=_NONE_SPECIES_ID,
        now=now,
        max_now=max_now,
        from_page=from_page,
        active_page="records",
    )


@catch_bp.post("/catch/<int:catch_id>/edit")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def catch_edit_submit(catch_id):
    record = catch_dao.get_catch_by_id(catch_id)
    if not record or not _can_edit(record):
        return redirect(url_for("catch.catch_list"))

    date_checked = request.form.get("date_checked", "").strip()
    species_id = request.form.get("species_id", "").strip()
    sex = request.form.get("sex", "") or None
    maturity = request.form.get("maturity", "") or None
    status_id = request.form.get("status_id", "").strip()
    rebaited = request.form.get("rebaited", "").strip()
    bait_id = request.form.get("bait_id", "").strip()
    condition_id = request.form.get("condition_id", "").strip()
    strikes_raw = request.form.get("strikes", "").strip()
    notes = request.form.get("notes", "") or None

    error = None
    strikes = 0
    species_id_int = _NONE_SPECIES_ID
    bait_id_int = _NONE_BAIT_ID

    if not all([date_checked, status_id, rebaited, condition_id, strikes_raw]):
        error = "Please fill in all required fields."

    if not error:
        try:
            if datetime.strptime(date_checked, "%Y-%m-%dT%H:%M") > datetime.now():
                error = "Date checked cannot be in the future."
        except ValueError:
            error = "Invalid date/time format."

    if not error:
        try:
            strikes = int(strikes_raw)
        except ValueError:
            error = "Strikes must be a valid whole number."

    if not error and strikes < 0:
        error = "Strikes must be 0 or greater."

    if not error and strikes > 0:
        if not species_id or int(species_id) == _NONE_SPECIES_ID:
            error = "Please select a species when strikes is greater than 0."

    if not error:
        if strikes == 0:
            species_id_int = _NONE_SPECIES_ID
            sex = None
            maturity = None
        else:
            species_id_int = int(species_id)

    if not error:
        if rebaited == "false":
            bait_id_int = _NONE_BAIT_ID
        else:
            bait_id_int = int(bait_id) if bait_id else _NONE_BAIT_ID

    if error:
        from_page = request.form.get("from_page", "list")
        now = record["date_checked"].strftime("%Y-%m-%dT%H:%M")
        max_now = datetime.now().strftime("%Y-%m-%dT%H:%M")
        return render_template(
            "catch/edit.html",
            record=record,
            species=catch_dao.get_species_for_edit(record["species_id"]),
            statuses=catch_dao.get_statuses_for_edit(record["status_id"]),
            baits=catch_dao.get_bait_types_for_edit(record["bait_id"]),
            conditions=catch_dao.get_conditions_for_edit(record["condition_id"]),
            error=error,
            none_species_id=_NONE_SPECIES_ID,
            now=now,
            max_now=max_now,
            from_page=from_page,
        )

    existing_date = record["date_checked"].strftime("%Y-%m-%dT%H:%M")
    changed = (
        date_checked != existing_date
        or species_id_int != record["species_id"]
        or sex != record["sex"]
        or maturity != record["maturity"]
        or int(status_id) != record["status_id"]
        or (rebaited == "true") != record["rebaited"]
        or bait_id_int != record["bait_id"]
        or int(condition_id) != record["condition_id"]
        or strikes != record["strikes"]
        or notes != record["notes"]
    )

    if not changed:
        flash("No changes were made.", "info")
        return redirect(url_for("catch.catch_list"))

    catch_dao.update_catch_record(
        catch_id=catch_id,
        date_checked=date_checked,
        species_id=species_id_int,
        sex=sex,
        maturity=maturity,
        status_id=int(status_id),
        rebaited=rebaited,
        bait_id=bait_id_int,
        condition_id=int(condition_id),
        strikes=strikes,
        notes=notes,
        updated_by=session["user_id"],
    )

    flash("Catch record updated successfully.", "success")
    return redirect(url_for("catch.catch_list"))
