# new limit trap add by frank

from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from traptrack.dao import trap_dao
from traptrack.dao import line_dao
from . import constant

# limit trap in the area
from shapely.geometry import shape, Point

admin_traps_bp = Blueprint("admin_traps", __name__)


def _is_admin():
    return session.get("role") == constant.UserRole.ADMIN.value
# limit trap in the area
def is_point_inside_line_boundary(boundary_geojson, latitude, longitude):
    """
    Check if trap location is inside the line boundary polygon.
    """

    if not boundary_geojson:
        flash("Line boundary must be defined before adding traps.","danger")

        return False   
    # boundary permitted by frank
    try:
        polygon = shape(boundary_geojson)

        #longitude first
        point = Point(float(longitude), float(latitude))

        return polygon.contains(point) or polygon.touches(point)

    except Exception:
        return False
    
    

@admin_traps_bp.route("/admin/traps/create", methods=["GET", "POST"])
def admin_create_trap():
    if not _is_admin():
        return render_template("auth/access_denied.html"), 403

    selected_line_id = request.args.get("line_id") or request.form.get("line_id")
    lines = []#lock line
    trap_types = trap_dao.list_trap_types()

    selected_line = None
    existing_traps = []
    suggested_trap_code = None

    if selected_line_id:
        try:
            selected_line_id = int(selected_line_id)
            selected_line = line_dao.get_line(selected_line_id)
            existing_traps = trap_dao.list_traps_by_line(selected_line_id)
            suggested_trap_code = trap_dao.get_next_trap_code_for_line(selected_line_id)

            if selected_line and not selected_line.get("active"):
                flash("This line is inactive. Trap creation is disabled.", "danger")
                return redirect(
                    url_for("admin_lines.admin_line_detail",
                            line_id=selected_line.line_id)
                )
            
        except ValueError:
            selected_line_id = None


    if request.method == "POST":
        trap_type_id = request.form.get("trap_type_id")
        # line_id = request.form.get("line_id")
        line_id = selected_line_id   #Don't trust the form
        latitude = request.form.get("latitude")
        longitude = request.form.get("longitude")

        if line_id:
            try:
                selected_line = line_dao.get_line(int(line_id))
                existing_traps = trap_dao.list_traps_by_line(int(line_id))
                suggested_trap_code = trap_dao.get_next_trap_code_for_line(int(line_id))
            except ValueError:
                pass

        if not trap_type_id:
            flash("Trap type is required.", "danger")
            return render_template(
                "line/admin_create_trap_map.html",
                lines=lines,
                trap_types=trap_types,
                selected_line=selected_line,
                existing_traps=existing_traps,
                suggested_trap_code=suggested_trap_code
            )

        if not line_id:
            flash("Line is required.", "danger")
            return render_template(
                "line/admin_create_trap_map.html",
                lines=lines,
                trap_types=trap_types,
                selected_line=selected_line,
                existing_traps=existing_traps,
                suggested_trap_code=suggested_trap_code
            )

        if not latitude or not longitude:
            flash("Please click on the map to choose a trap location.", "danger")
            return render_template(
                "line/admin_create_trap_map.html",
                lines=lines,
                trap_types=trap_types,
                selected_line=selected_line,
                existing_traps=existing_traps,
                suggested_trap_code=suggested_trap_code
            )
# add by frank to limit boundary
        try:
            latitude_value = float(latitude)
            longitude_value = float(longitude)
        except (TypeError, ValueError):
            flash("Please enter valid numeric coordinates.", "danger")
            return render_template(
                "line/admin_create_trap_map.html",
                lines=lines,
                trap_types=trap_types,
                selected_line=selected_line,
                existing_traps=existing_traps,
                suggested_trap_code=suggested_trap_code,
                form_data=request.form
            )
            
            
        generated_trap_code = trap_dao.get_next_trap_code_for_line(int(line_id))

        # Check trap is inside boundary by frank
        if selected_line and selected_line.get("boundary_geojson"):

            inside = is_point_inside_line_boundary(
                selected_line.get("boundary_geojson"),
                latitude_value,
                longitude_value
            )

        if not inside:
            flash("Trap must be placed inside the line boundary.", "danger")
            return render_template(
                "line/admin_create_trap_map.html",
                lines=lines,
                trap_types=trap_types,
                selected_line=selected_line,
                existing_traps=existing_traps,
                suggested_trap_code=suggested_trap_code,
                form_data={
                    "trap_type_id": trap_type_id,
                    "latitude": latitude,
                    "longitude": longitude
                }
            )
                
                


        if not generated_trap_code:
            flash("Failed to generate trap code.", "danger")
            return render_template(
                "line/admin_create_trap_map.html",
                lines=lines,
                trap_types=trap_types,
                selected_line=selected_line,
                existing_traps=existing_traps,
                suggested_trap_code=suggested_trap_code
            )

        try:
            trap_dao.create_trap(
                trap_code=generated_trap_code,
                trap_type_id=int(trap_type_id),
                line_id=int(line_id),
                latitude=latitude_value,
                longitude=longitude_value,
                active=True,
                created_by=session.get("user_id")
            )
        except Exception as e:
            if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                flash(
                    f"Trap code '{generated_trap_code}' already exists. Please try again.",
                    "danger"
                )
            else:
                flash("Failed to create trap.", "danger")

            return render_template(
                "line/admin_create_trap_map.html",
                lines=lines,
                trap_types=trap_types,
                selected_line=selected_line,
                existing_traps=existing_traps,
                suggested_trap_code=suggested_trap_code
            )

        flash(f"Trap {generated_trap_code} created successfully.", "success")
        return redirect(url_for("admin_lines.admin_line_detail", line_id=int(line_id)))

        
    return render_template(
        "line/admin_create_trap_map.html",
        lines=lines,
        trap_types=trap_types,
        selected_line=selected_line,
        existing_traps=existing_traps,
        suggested_trap_code=suggested_trap_code

    )
    
    
    
@admin_traps_bp.route("/admin/traps/<int:trap_id>")
def admin_trap_detail(trap_id):

    if not _is_admin():
        return render_template("auth/access_denied.html"),403

    trap = trap_dao.get_trap(trap_id)

    if not trap:
        flash("Trap not found","danger")
        return redirect(url_for("admin_lines.admin_lines_list"))

    return render_template(
        "trap/admin_trap_detail.html",
        trap=trap
    )
    
    
@admin_traps_bp.post("/admin/traps/<int:trap_id>/retire")
def admin_deactivate_trap(trap_id):

    if not _is_admin():
        return render_template("auth/access_denied.html"),403

    trap = trap_dao.get_trap(trap_id)

    trap_dao.update_trap_active(trap_id,False)

    flash("Trap retired","success")

    return redirect(
        url_for(
            "admin_lines.admin_line_detail",
            line_id=trap["line_id"]
        )
    )
    
    
    
@admin_traps_bp.post("/admin/traps/<int:trap_id>/activate")
def admin_activate_trap(trap_id):

    if not _is_admin():
        return render_template("auth/access_denied.html"),403

    trap = trap_dao.get_trap(trap_id)

    trap_dao.update_trap_active(trap_id,True)

    flash("Trap activated","success")

    return redirect(
        url_for(
            "admin_lines.admin_line_detail",
            line_id=trap["line_id"]
        )
    )