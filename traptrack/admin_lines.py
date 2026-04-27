from flask import Blueprint, render_template, request, redirect, url_for, flash, session
import json
from traptrack.dao import trap_dao#new add
from traptrack.dao import line_dao
from . import constant
from shapely.geometry import shape
admin_lines_bp = Blueprint("admin_lines", __name__)


def _is_admin():
    return session.get("role") == constant.UserRole.ADMIN.value

# #new add by frank
@admin_lines_bp.get("/admin/lines")
def admin_lines_list():
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    q_line_name = (request.args.get("line_name") or "").strip() or None
    q_operator = (request.args.get("operator") or "").strip() or None
    q_created_by = (request.args.get("created_by") or "").strip() or None
    q_status = (request.args.get("status") or "").strip() or None
    
    
     # add dropdown 
    q_line_name_select = (request.args.get("line_name_select") or "").strip() or None
    q_operator_select = (request.args.get("operator_select") or "").strip() or None
    q_created_by_select = (request.args.get("created_by_select") or "").strip() or None
    
    page = request.args.get("page", default=1, type=int)

    active = None
    if q_status == "active":
        active = True
    elif q_status == "inactive":
        active = False

    page_result = line_dao.list_lines_page(
        line_name=q_line_name,
        operator=q_operator,
        created_by=q_created_by,
        line_name_select=q_line_name_select,
        operator_select=q_operator_select,
        created_by_select=q_created_by_select,
        active=active,
        page=page,
        page_size=10
    )
    line_name_options = line_dao.list_line_name_options()
    operator_options = line_dao.list_operator_options()
    creator_options = line_dao.list_creator_options()
    
    return render_template(
        "line/admin_lines.html",
        page_result=page_result,
        line_name_filter=q_line_name or "",
        operator_filter=q_operator or "",
        created_by_filter=q_created_by or "",
        status_filter=q_status or "",
        
        line_name_select_filter=q_line_name_select or "",
        operator_select_filter=q_operator_select or "",
        created_by_select_filter=q_created_by_select or "",
        
        line_name_options=line_name_options,
        operator_options=operator_options,
        creator_options=creator_options,
    )


@admin_lines_bp.route("/admin/lines/create", methods=["GET", "POST"])
def admin_create_line():
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    if request.method == "POST":
        line_name = (request.form.get("line_name") or "").strip()
        line_type = (request.form.get("line_type") or "Trap").strip()
        description = (request.form.get("description") or "").strip()

        boundary_raw = request.form.get("boundary_geojson") or ""
        track_raw = request.form.get("track_geojson") or ""
        center_latitude = request.form.get("center_latitude") or None
        center_longitude = request.form.get("center_longitude") or None

        if not line_name:
            flash("Line name is required.", "danger")
            return render_template("line/admin_create_line_map.html")

        boundary_geojson = json.loads(boundary_raw) if boundary_raw else None
        track_geojson = json.loads(track_raw) if track_raw else None
        
        
            
            
        # add judgement for line in the boundary 
        if not boundary_geojson:
            flash("Boundary is required. Please draw a boundary polygon.", "danger")
            return render_template("line/admin_create_line_map.html")

        if not track_geojson:
            flash("Track is required. Please draw a track line.", "danger")
            return render_template("line/admin_create_line_map.html")

        try:
            boundary_shape = shape(boundary_geojson)
            track_shape = shape(track_geojson)

            if not boundary_shape.covers(track_shape):
                flash("The track line must be inside the boundary polygon.", "danger")
                return render_template("line/admin_create_line_map.html")

        except Exception:
            flash("Invalid map geometry. Please redraw the boundary and track.", "danger")
            return render_template("line/admin_create_line_map.html")


        existing = line_dao.get_line_by_name(line_name)
        if existing:
            flash(
                f"Line name '{line_name}' already exists. Please choose a different name.",
                "danger"
            )
            return render_template("line/admin_create_line_map.html")

        try:
            line_dao.create_line(
                line_name=line_name,
                line_type=line_type,
                description=description,
                boundary_geojson=boundary_geojson,
                track_geojson=track_geojson,
                center_latitude=center_latitude,
                center_longitude=center_longitude,
                created_by=session["user_id"]
            )
        except Exception as e:
            if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                flash(
                    f"Line name '{line_name}' already exists. Please choose a different name.",
                    "danger"
                )
            else:
                flash("Failed to create line.", "danger")

            return render_template("line/admin_create_line_map.html")

        flash("Line created successfully.", "success")
        return redirect(url_for("admin_lines.admin_lines_list"))

    return render_template("line/admin_create_line_map.html")

#new add by frank
@admin_lines_bp.get("/admin/lines/<int:line_id>")
def admin_line_detail(line_id):#change permission
    if session.get("role") not in [
        constant.UserRole.ADMIN.value,
        constant.UserRole.OPERATOR.value
    ]:
        return render_template("auth/access_denied.html"), 403

    line = line_dao.get_line(line_id)

    if not line:
        return render_template(
            "line/admin_line_detail.html",
            line=None,
            traps=[],
            operators=[],
            all_operators=[]
        )

    # traps = line_dao.get_traps_by_line_id(line_id)
    traps = trap_dao.get_traps_by_line_id(line_id, include_inactive=True)
    operators = line_dao.list_operators_for_line(line_id)
    all_operators = line_dao.list_all_operators()
 
#  filter popup operators name 
    assigned_ids = {op["user_id"] for op in operators}
    available_operators = [
        op for op in all_operators
        if op["user_id"] not in assigned_ids
    ]
    
    
    return render_template(
        "line/admin_line_detail.html",
        line=line,
        traps=traps,
        operators=operators,
        all_operators=all_operators,
        available_operators=available_operators
    )


@admin_lines_bp.route("/admin/lines/<int:line_id>/edit", methods=["GET", "POST"])
def admin_edit_line(line_id):
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    line = line_dao.get_line(line_id)
    traps = trap_dao.get_traps_by_line_id(line_id)

    if not line:
        flash("Line not found.", "danger")
        return redirect(url_for("admin_lines.admin_lines_list"))

    if not line.get("active"):#deny invalid lines
        flash("This line is inactive. Editing is disabled.", "danger")
        return redirect(url_for("admin_lines.admin_line_detail", line_id=line_id))

    if request.method == "POST":
        line_name = (request.form.get("line_name") or "").strip()
        description = (request.form.get("description") or "").strip()

        boundary_raw = request.form.get("boundary_geojson") or ""
        track_raw = request.form.get("track_geojson") or ""
        center_latitude = request.form.get("center_latitude") or None
        center_longitude = request.form.get("center_longitude") or None

        if not line_name:
            flash("Line name is required.", "danger")
            return render_template(
                "line/admin_edit_line_map.html",
                line=line,
                traps=traps
            )
# prevent delete boundary and lines
        if not boundary_raw or boundary_raw == "null":
            flash("Boundary is required. Please keep a boundary polygon on the map.", "danger")
            return render_template(
                "line/admin_edit_line_map.html",
                line=line,
                traps=traps
            )
# prevent delete boundary and lines
        if not track_raw or track_raw == "null":
            flash("Track is required. Please keep a track line on the map.", "danger")
            return render_template(
                "line/admin_edit_line_map.html",
                line=line,
                traps=traps
            )

# duplicated name check
        duplicate = line_dao.get_other_line_by_name(line_name, line_id)
        if duplicate:
            line["line_name"] = line_name
            line["description"] = description
            flash(
                f"Line name '{line_name}' already exists. Please choose a different name.",
                "danger"
            )
            return render_template(
                "line/admin_edit_line_map.html",
                line=line,
                traps=traps
            )

        boundary_geojson = json.loads(boundary_raw) if boundary_raw else None
        track_geojson = json.loads(track_raw) if track_raw else None
        
        try:
            boundary_shape = shape(boundary_geojson)
            track_shape = shape(track_geojson)

            if not boundary_shape.covers(track_shape):
                flash("The track line must be inside the boundary polygon.", "danger")
                return render_template(
                    "line/admin_edit_line_map.html",
                    line=line,
                    traps=traps
                )

        except Exception:
            flash("Invalid map geometry. Please redraw the boundary and track.", "danger")
            return render_template(
                "line/admin_edit_line_map.html",
                line=line,
                traps=traps
            )
            
            
        # check if anything actually changed
        no_change = (
            line_name == line["line_name"] and
            description == (line["description"] or "") and
            boundary_geojson == line["boundary_geojson"] and
            track_geojson == line["track_geojson"]
        )
        if no_change:
            flash("No changes detected.", "info")
            return redirect(
                url_for("admin_lines.admin_line_detail",
                line_id=line_id)
            )
            
            
        try:
            line_dao.update_line(
                line_id=line_id,
                line_name=line_name,
                description=description,
                boundary_geojson=boundary_geojson,
                track_geojson=track_geojson,
                center_latitude=center_latitude,
                center_longitude=center_longitude
            )
        except Exception as e:
            if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                flash(
                    f"Line name '{line_name}' already exists. Please choose a different name.",
                    "danger"
                )
            else:
                flash("Failed to update line.", "danger")

            line["line_name"] = line_name
            line["description"] = description

            return render_template(
                "line/admin_edit_line_map.html",
                line=line,
                traps=traps
            )

        flash("Line updated successfully.", "success")
        return redirect(url_for("admin_lines.admin_line_detail", line_id=line_id))

    return render_template(
        "line/admin_edit_line_map.html",
        line=line,
        traps=traps
    )

# link retired line and trap belong to this line
@admin_lines_bp.post("/admin/lines/<int:line_id>/deactivate")
def admin_deactivate_line(line_id):
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    line = line_dao.get_line(line_id)
    if not line:
        flash("Line not found.", "danger")
        return redirect(url_for("admin_lines.admin_lines_list"))

    line_dao.update_line_active(line_id, False)
    trap_dao.retire_traps_by_line_id(line_id)

    flash("Line retired successfully. All related traps were also retired.", "success")
    return redirect(url_for("admin_lines.admin_lines_list"))

# link adtivated line and trap belong to this line
@admin_lines_bp.post("/admin/lines/<int:line_id>/activate")
def admin_activate_line(line_id):
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    line = line_dao.get_line(line_id)
    if not line:
        flash("Line not found.", "danger")
        return redirect(url_for("admin_lines.admin_lines_list"))

    line_dao.update_line_active(line_id, True)

    flash("Line activated successfully. Related traps remain retired until reactivated individually.", "success")
    return redirect(url_for("admin_lines.admin_lines_list"))


#add line for operaror
@admin_lines_bp.post("/admin/lines/<int:line_id>/operators/add")
def admin_add_operator_to_line(line_id):
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    #After the permission check, before the actual business logic
    line = line_dao.get_line(line_id)
    if not line or not line.get("active"):
        flash("This line is inactive. Operator assignment is disabled.", "danger")
        return redirect(url_for("admin_lines.admin_line_detail", line_id=line_id))

    operator_id = request.form.get("operator_id")

    if not operator_id:
        flash("Please select an operator.", "danger")
        return redirect(url_for("admin_lines.admin_line_detail", line_id=line_id))

    try:
        line_dao.assign_operator_to_line(int(operator_id), line_id)
        flash("Operator assigned successfully.", "success")
    except Exception:
        flash("Failed to assign operator.", "danger")

    return redirect(url_for("admin_lines.admin_line_detail", line_id=line_id))


#remove for operator
@admin_lines_bp.post("/admin/lines/<int:line_id>/operators/<int:user_id>/remove")
def admin_remove_operator_from_line(line_id, user_id):
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    # After permission check, before deletion
    line = line_dao.get_line(line_id)
    if not line or not line.get("active"):
        flash("This line is inactive. Operator assignment is disabled.", "danger")
        return redirect(url_for("admin_lines.admin_line_detail", line_id=line_id))

    try:
        line_dao.remove_operator_from_line(user_id, line_id)
        flash("Operator removed successfully.", "success")
    except Exception as e:
        print("REMOVE OPERATOR ERROR:", e)
        flash("Failed to remove operator.", "danger")

    return redirect(url_for("admin_lines.admin_line_detail", line_id=line_id))


# Add a read-only operator route

@admin_lines_bp.get("/admin/line-assignments")
def view_line_assignments():
    if "user_id" not in session:
        return redirect(url_for("login"))

    role = session.get("role")
    user_id = session.get("user_id")

    if role == constant.UserRole.ADMIN.value:
        assignments = line_dao.list_line_assignments_for_admin()
    elif role == constant.UserRole.OPERATOR.value:
        assignments = line_dao.list_line_assignments_for_operator(user_id)
    else:
        return render_template("auth/access_denied.html"), 403

    return render_template(
        "line/line_assignments.html",
        assignments=assignments
    )