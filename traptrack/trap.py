from flask import Blueprint, render_template, request, redirect, url_for, jsonify,flash, session
from traptrack.dao import trap_dao
from . import constant
from .user import login_required, role_required
# add by frank to limit admin to restore a trap which its parent line has been retired
from traptrack.dao import trap_dao, line_dao

trap_bp = Blueprint('trap', __name__, url_prefix='/trap')
# add by frank to limit add trap outside the boundary
from shapely.geometry import shape, Point

def _get_selected_line(line_id):
    """
    Retrieve the selected line if a line ID is provided.

    Args:
        line_id: The ID of the selected line.

    Returns:
        The matching line record, or None if no line ID is given.
    """
    if not line_id:
        return None
    return trap_dao.get_line_by_id(line_id)

def _is_point_inside_line_boundary(boundary_geojson, latitude, longitude):
    """
    Check whether a given point falls within a line's boundary.

    Args:
        boundary_geojson: The GeoJSON boundary data of the line.
        latitude: The latitude of the point to check.
        longitude: The longitude of the point to check.

    Returns:
        True if the point is inside or on the boundary, False otherwise.
        Returns False if no boundary data is provided.
    """
    if not boundary_geojson:
        return False

    try:
        polygon = shape(boundary_geojson)
        point = Point(float(longitude), float(latitude))
        return polygon.contains(point) or polygon.touches(point)
    except Exception:
        return False



def _list_filter_options(traps):
    """
    Build filter options for the trap list page.

    Args:
        traps: A list of trap records.

    Returns:
        A dictionary containing available line names, trap types,
        and status options for filtering.
    """
    lines = []
    trap_types = []
    seen_lines = set()
    seen_types = set()

    for trap in traps:
        line_name = trap.get("line_name")
        trap_name = trap.get("trap_name")
        if line_name and line_name not in seen_lines:
            lines.append(line_name)
            seen_lines.add(line_name)
        if trap_name and trap_name not in seen_types:
            trap_types.append(trap_name)
            seen_types.add(trap_name)

    return {
        "lines": sorted(lines),
        "trap_types": sorted(trap_types),
        "statuses": ["Active", "Retired"],
    }


@trap_bp.route("/")
@login_required
def trap_list_all():
    """
    Display the trap overview page with all traps across all lines.

    Returns:
        The rendered trap list page with trap data and filter options.
    """
    trap_code = request.args.get("trap_code") or None
    line_name = request.args.get("line_name") or None
    status = request.args.get("status") or None
    trap_type = request.args.get("trap_type") or None
    page = int(request.args.get("page", 1))

    page_result = trap_dao.list_traps_page(
        trap_code=trap_code,
        line_name=line_name,
        status=status,
        trap_type=trap_type,
        page=page,
    )

    filter_options = _list_filter_options(trap_dao.get_all_traps())

    return render_template(
        "trap/list.html",
        page_result=page_result,
        line_id=None,
        current_line=None,
        filter_options=filter_options,
        trap_code=trap_code or "",
        line_name=line_name or "",
        status=status or "",
        trap_type=trap_type or "",
        active_page="traps",
    )


@trap_bp.route("/list/<int:line_id>")
@login_required
def trap_list(line_id):
    """
    List traps for a specific line.

    Args:
        line_id: The ID of the line whose traps are to be listed.

    Returns:
        A rendered template showing the paginated trap list for the specified line.
    """
    trap_code = request.args.get("trap_code") or None
    status = request.args.get("status") or None
    trap_type = request.args.get("trap_type") or None
    page = int(request.args.get("page", 1))

    current_line = trap_dao.get_line_by_id(line_id)
    line_map_data = trap_dao.get_all_line_map_data(line_id=line_id)

    page_result = trap_dao.list_traps_page(
        line_id=line_id,
        trap_code=trap_code,
        status=status,
        trap_type=trap_type,
        page=page,
    )

    filter_options = _list_filter_options(trap_dao.get_traps_by_line_id(line_id))

    return render_template(
        "trap/list.html",
        page_result=page_result,
        line_id=line_id,
        current_line=current_line,
        line_map_data=line_map_data,
        filter_options=filter_options,
        trap_code=trap_code or "",
        status=status or "",
        trap_type=trap_type or "",
        active_page="traps",
    )



@trap_bp.route("/view/<int:trap_id>")
@login_required
def trap_view(trap_id):
    """
    Display the detail page for a single trap.

    This function retrieves the trap and its related line data so the
    trap details and map information can be shown on the view page.

    Args:
        trap_id: The ID of the trap to display.

    Returns:
        The rendered trap detail page, or an error page if the trap
        cannot be found.
    """
    trap = trap_dao.get_trap_by_id(trap_id)
    if not trap:
        return render_template(
            "auth/result.html",
            resp={
                "success": False,
                "message": "Trap not found.",
                "goback_func": "window.location.href='/trap'",
            },
        )

    selected_line = _get_selected_line(trap["line_id"])
    return render_template("trap/view.html", trap=trap, selected_line=selected_line)

@trap_bp.route("/suggest-code/<int:line_id>")
@login_required
@role_required(constant.UserRole.ADMIN.value)
def trap_suggest_code(line_id):
    """
    Return a suggested trap code for the selected line.

    This function supports the Add Trap form by providing a default
    trap code based on the chosen line.

    Args:
        line_id: The ID of the selected line.

    Returns:
        A JSON response containing the suggested trap code.
    """
    suggested_code = trap_dao.suggest_trap_code(line_id)
    return jsonify({"trap_code": suggested_code})

@trap_bp.route("/line-map/<int:line_id>")
@login_required
def trap_line_map(line_id):
    line = trap_dao.get_line_by_id(line_id)
    if not line:
        return jsonify({})
    
    traps = trap_dao.list_traps_by_line(line_id)
    existing_traps = [
        {
            "trap_id": t["trap_id"],
            "trap_code": t["trap_code"],
            "latitude": float(t["latitude"]),
            "longitude": float(t["longitude"]),
            "active": t["active"]
        }
        for t in traps
    ]
    
    result = dict(line)
    result["existing_traps"] = existing_traps
    return jsonify(result)



@trap_bp.route("/add", methods=["GET", "POST"])
@login_required
@role_required(constant.UserRole.ADMIN.value)
def trap_add():
    """
    Display and process the Add Trap form.

    This function supports the trap creation feature by loading form
    data, preselecting a line when provided, suggesting a trap code,
    validating user input, and creating a new trap record.

    Returns:
        The rendered Add Trap page or a redirect to the trap detail
        page after successful creation.
    """
    trap_types = trap_dao.get_all_trap_types()
    lines = trap_dao.list_active_lines()

    prefill_line_id = request.args.get("line_id", type=int)
    selected_line = _get_selected_line(prefill_line_id)


    if request.method == "POST":
        trap_type_id = request.form.get("trap_type_id")
        line_id = request.form.get("line_id")
        # line_id = selected_line_id    #Don't trust the form
        latitude = request.form.get("latitude")
        longitude = request.form.get("longitude")
        created_by=session.get("user_id")

        error = None

        if not trap_type_id:
            error = "Trap type is required."
        elif not line_id:
            error = "Line is required."
        elif not latitude or not longitude:
            error = "Latitude and longitude are required."

        if error:
            selected_line = _get_selected_line(int(line_id)) if line_id else selected_line
            return render_template(
                "trap/add.html",
                trap_types=trap_types,
                lines=lines,
                selected_line=selected_line,
                error=error,
                form=request.form,
            )
        #  boundary validation by frank
        selected_line = _get_selected_line(int(line_id)) if line_id else None

        if selected_line and selected_line.get("boundary_geojson"):
            try:
                lat = float(latitude)
                lng = float(longitude)

                boundary_shape = shape(selected_line["boundary_geojson"])
                point = Point(lng, lat)  # 

                if not boundary_shape.contains(point):
                    return render_template(
                        "trap/add.html",
                        trap_types=trap_types,
                        lines=lines,
                        selected_line=selected_line,
                        error="Trap must be placed inside the line boundary.",
                        form=request.form,
                    )

            except Exception:
                return render_template(
                    "trap/add.html",
                    trap_types=trap_types,
                    lines=lines,
                    selected_line=selected_line,
                    error="Invalid coordinates.",
                    form=request.form,
                )
                
                
                
        trap_code = trap_dao.get_next_trap_code_for_line(int(line_id))
        if not trap_code:
            selected_line = _get_selected_line(int(line_id)) if line_id else selected_line
            return render_template(
            "trap/add.html",
            trap_types=trap_types,
            lines=lines,
            selected_line=selected_line,
            error="Failed to generate trap code.",
            form=request.form,
            )


        trap_id = trap_dao.create_trap(
            trap_code=trap_code,
            trap_type_id=int(trap_type_id),
            line_id=int(line_id),
            latitude=latitude,
            longitude=longitude,
            created_by=created_by
        )

        if trap_id:
            flash("Trap added successfully.", "success")
            return redirect(url_for("trap.trap_view", trap_id=trap_id))

        selected_line = _get_selected_line(int(line_id)) if line_id else selected_line
        return render_template(
            "trap/add.html",
            trap_types=trap_types,
            lines=lines,
            selected_line=selected_line,
            error="Failed to create trap.",
            form=request.form,
        )

    return render_template(
        "trap/add.html",
        trap_types=trap_types,
        lines=lines,
        selected_line=selected_line,
        error=None,
        form={"line_id": str(prefill_line_id) if prefill_line_id else ""},
    )


@trap_bp.route("/edit/<int:trap_id>", methods=["GET", "POST"])
@login_required
@role_required(constant.UserRole.ADMIN.value)
def trap_edit(trap_id):
    """
    Display and process the Edit Trap form.

    This function supports the trap editing feature by loading the
    existing trap data, validating submitted changes, and updating
    the trap record when the form is submitted.

    Args:
        trap_id: The ID of the trap to edit.

    Returns:
        The rendered Edit Trap page, a redirect to the trap detail
        page after a successful update, or an error page if the trap
        cannot be found.
    """
    trap = trap_dao.get_trap_by_id(trap_id)
    trap_types = trap_dao.get_all_trap_types()

    if not trap:
        return render_template(
            "auth/result.html",
            resp={
                "success": False,
                "message": "Trap not found.",
                "goback_func": "window.location.href='/trap'",
            },
        )

    selected_line = _get_selected_line(trap["line_id"])
    if request.method == "POST":
        trap_code = trap["trap_code"]  
        trap_type_id = request.form.get("trap_type_id")
        latitude = request.form.get("latitude")
        longitude = request.form.get("longitude")

        error = None


        if not trap_type_id:
            error = "Trap type is required."
        elif not latitude or not longitude:
            error = "Latitude and longitude are required."

        if selected_line and selected_line.get("boundary_geojson"):
            inside = _is_point_inside_line_boundary(
                selected_line.get("boundary_geojson"),
                latitude,
                longitude,
            )
            if not inside:
                error = "Trap must be placed inside the line boundary."


        if error:
            trap_data = dict(trap)
            trap_data["trap_code"] = trap_code
            trap_data["trap_type_id"] = int(trap_type_id) if trap_type_id else None
            trap_data["latitude"] = latitude
            trap_data["longitude"] = longitude
            return render_template(
                "trap/edit.html",
                trap=trap_data,
                trap_types=trap_types,
                selected_line=selected_line,
                error=error,
            )

        ok = trap_dao.update_trap(
            trap_id=trap_id,
            trap_code=trap_code,
            trap_type_id=int(trap_type_id),
            latitude=latitude,
            longitude=longitude,
        )

        if ok:
            flash("Trap updated successfully.", "success")
            from_page = request.args.get('from_page', '')
            return redirect(url_for("trap.trap_view", trap_id=trap_id, from_page=from_page))

        return render_template(
            "trap/edit.html",
            trap=trap,
            trap_types=trap_types,
            selected_line=selected_line,
            error="Failed to update trap.",
        )

    return render_template(
        "trap/edit.html",
        trap=trap,
        trap_types=trap_types,
        selected_line=selected_line,
        error=None,
    )


@trap_bp.route("/retire/<int:trap_id>", methods=["POST"])
@login_required
@role_required(constant.UserRole.ADMIN.value)
def trap_retire(trap_id):
    """
    Mark a trap as retired.

    This function supports the trap status management feature by
    changing the selected trap from active to retired.

    Args:
        trap_id: The ID of the trap to retire.

    Returns:
        A redirect to the trap detail page if successful, or an
        error page if the trap cannot be found or updated.
    """
    trap = trap_dao.get_trap_by_id(trap_id)
    if not trap:
        return render_template(
            "auth/result.html",
            resp={
                "success": False,
                "message": "Trap not found.",
                "goback_func": "window.location.href='/trap'",
            },
        )

    ok = trap_dao.set_trap_active(trap_id, False)
    if ok:
        flash("Trap retired successfully.", "success")
        return redirect(url_for("trap.trap_list_all"))

    return render_template(
        "auth/result.html",
        resp={
            "success": False,
            "message": "Failed to retire trap.",
            "goback_func": f"window.location.href='/trap/view/{trap_id}'",
        },
    )


# closed by frank to limit admin to restore a trap which its parent line has been retired

# @trap_bp.route("/restore/<int:trap_id>", methods=["POST"])
# @login_required
# @role_required(constant.UserRole.ADMIN.value)
# def trap_restore(trap_id):
#     """
#     Restore a retired trap to active status.

#     This function supports the trap status management feature by
#     changing the selected trap from retired back to active.

#     Args:
#         trap_id: The ID of the trap to restore.

#     Returns:
#         A redirect to the trap detail page if successful, or an
#         error page if the trap cannot be found or updated.
#     """

#     trap = trap_dao.get_trap_by_id(trap_id)
#     if not trap:
#         return render_template(
#             "auth/result.html",
#             resp={
#                 "success": False,
#                 "message": "Trap not found.",
#                 "goback_func": "window.location.href='/trap'",
#             },
#         )

#     ok = trap_dao.set_trap_active(trap_id, True)
#     if ok:
#         flash("Trap restored successfully.", "success")
#         return redirect(url_for("trap.trap_list_all"))

#     return render_template(
#         "auth/result.html",
#         resp={
#             "success": False,
#             "message": "Failed to restore trap.",
#             "goback_func": f"window.location.href='/trap/view/{trap_id}'",
#         },
#     )


# added by frank to limit admin to restore a trap which its parent line has been retired
@trap_bp.route("/restore/<int:trap_id>", methods=["POST"])
@login_required
@role_required(constant.UserRole.ADMIN.value)
def trap_restore(trap_id):
    """
    Restore a retired trap to active status.

    A trap can only be restored if its parent line is active.
    """

    trap = trap_dao.get_trap_by_id(trap_id)
    if not trap:
        return render_template(
            "auth/result.html",
            resp={
                "success": False,
                "message": "Trap not found.",
                "goback_func": "window.location.href='/trap'",
            },
        )

    parent_line = line_dao.get_line(trap["line_id"])
    if not parent_line:
        return render_template(
            "auth/result.html",
            resp={
                "success": False,
                "message": "Parent line not found.",
                "goback_func": "window.location.href='/trap'",
            },
        )

    if not parent_line["active"]:
        flash(
            "This trap cannot be restored because its line is retired. Please activate the line first.",
            "danger"
        )
        return redirect(url_for("trap.trap_list_all"))

    ok = trap_dao.set_trap_active(trap_id, True)
    if ok:
        flash("Trap restored successfully.", "success")
        return redirect(url_for("trap.trap_list_all"))

    return render_template(
        "auth/result.html",
        resp={
            "success": False,
            "message": "Failed to restore trap.",
            "goback_func": f"window.location.href='/trap/view/{trap_id}'",
        },
    )