from flask import Blueprint, render_template, session, abort

from .user import login_required, role_required

from traptrack import db
from traptrack.dao import user_dao

from traptrack import constant

from flask import request, render_template, session, flash, redirect, url_for
from traptrack.dao import line_dao, trap_dao
"""
Admin routes for the Flask web application.
"""
operator_bp = Blueprint("operator", __name__)

def register_routes(app):
    @app.get("/operator/home")
    @login_required
    @role_required(constant.UserRole.OPERATOR.value)
    def operator_home():
        # query some statistics
        user_id = session.get("user_id")
        user = user_dao.get_user_by_id(user_id) if user_id else None
        profile_progress = user_dao.get_profile_progress(user_id) if user_id else 0

        stats = {
            "assigned_lines": 0,
            "managed_traps": 0,
            "records_added": 0,
        }
        recent_records = []
        summary_cards = []

        cur = db.get_cursor()
        try:
            # Assigned active lines
            cur.execute("""
                SELECT COUNT(*) AS cnt
                FROM Operator_Line ol
                JOIN Lines l ON ol.line_id = l.line_id
                WHERE ol.user_id = %s
                  AND l.active = TRUE
            """, (user_id,))
            stats["assigned_lines"] = cur.fetchone()["cnt"] or 0

            # Active traps on assigned lines
            cur.execute("""
                SELECT COUNT(*) AS cnt
                FROM Operator_Line ol
                JOIN Lines l ON ol.line_id = l.line_id
                JOIN Traps t ON l.line_id = t.line_id
                WHERE ol.user_id = %s
                  AND l.active = TRUE
                  AND t.active = TRUE
            """, (user_id,))
            stats["managed_traps"] = cur.fetchone()["cnt"] or 0

            # Records created by this operator
            cur.execute("""
                SELECT COUNT(*) AS cnt
                FROM Trap_Catches
                WHERE operator_id = %s
            """, (user_id,))
            stats["records_added"] = cur.fetchone()["cnt"] or 0

            # Recent records created by this operator
            cur.execute("""
                SELECT
                    tc.catch_id,
                    tc.date_checked,
                    t.trap_code,
                    l.line_name,
                    s.species_name,
                    st.status_name,
                    bt.bait_name,
                    tc.notes
                FROM Trap_Catches tc
                JOIN Traps t ON tc.trap_id = t.trap_id
                JOIN Lines l ON t.line_id = l.line_id
                JOIN Species s ON tc.species_id = s.species_id
                JOIN Status st ON tc.status_id = st.status_id
                JOIN Bait_Type bt ON tc.bait_id = bt.bait_id
                WHERE tc.operator_id = %s
                ORDER BY tc.date_checked DESC, tc.catch_id DESC
                LIMIT 5
            """, (user_id,))
            recent_records = cur.fetchall() or []

            # Summary cards: assigned lines with catch counts
            cur.execute("""
                SELECT
                    l.line_name,
                    COUNT(tc.catch_id) AS catch_count
                FROM Operator_Line ol
                JOIN Lines l ON ol.line_id = l.line_id
                LEFT JOIN Traps t ON l.line_id = t.line_id
                LEFT JOIN Trap_Catches tc ON t.trap_id = tc.trap_id
                WHERE ol.user_id = %s
                  AND l.active = TRUE
                GROUP BY l.line_id, l.line_name
                ORDER BY l.line_name ASC
                LIMIT 3
            """, (user_id,))
            line_rows = cur.fetchall() or []

            if line_rows:
                summary_cards = [
                    {
                        "title": row["line_name"],
                        "description": "Trap catch records linked to your assigned line.",
                        "value": row["catch_count"],
                    }
                    for row in line_rows
                ]

        finally:
            cur.close()

        if not summary_cards:
            summary_cards = [
                {
                    "title": "Assigned Lines",
                    "description": "Active lines currently assigned to you.",
                    "value": stats["assigned_lines"],
                },
                {
                    "title": "Managed Traps",
                    "description": "Active traps on your assigned lines.",
                    "value": stats["managed_traps"],
                },
                {
                    "title": "Records Added",
                    "description": "Trap catch records you have submitted.",
                    "value": stats["records_added"],
                },
            ]
# Change 20260324 to resolve operator login issue
        return render_template(
            "auth/operator_home.html",
            user=user,
            stats=stats,
            profile_progress=profile_progress,
            recent_records=recent_records,
            summary_cards=summary_cards,
        )
# Added for operator login issues and add filter popup on the top
@operator_bp.get("/operator/lines")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def operator_lines():
    user_id = session.get("user_id")
    cur = db.get_cursor()

    # old fuzzy search
    q_line_name = (request.args.get("line_name") or "").strip() or None
    q_operator = (request.args.get("operator") or "").strip() or None
    q_created_by = (request.args.get("created_by") or "").strip() or None

    # dropdown filters
    q_line_name_select = (request.args.get("line_name_select") or "").strip() or None
    q_operator_select = (request.args.get("operator_select") or "").strip() or None
    q_created_by_select = (request.args.get("created_by_select") or "").strip() or None

    q_status = (request.args.get("status") or "").strip()

    try:
        sql = """
            SELECT
                l.line_id,
                l.line_name,
                l.description,
                l.active,
                l.created_at,
                CONCAT_WS(' ', u.first_name, u.last_name) AS created_by_name,

                COALESCE(ops.operator_names, '') AS operator_names,

                CASE
                    WHEN EXISTS (
                        SELECT 1
                        FROM Operator_Line ol2
                        WHERE ol2.line_id = l.line_id
                          AND ol2.user_id = %s
                    )
                    THEN TRUE
                    ELSE FALSE
                END AS is_mine,

                CASE
                    WHEN EXISTS (
                        SELECT 1
                        FROM Operator_Line ol3
                        WHERE ol3.line_id = l.line_id
                          AND ol3.user_id = %s
                    )
                    THEN 0
                    ELSE 1
                END AS sort_mine

            FROM Lines l

            LEFT JOIN Users u
                ON l.created_by = u.user_id

            LEFT JOIN (
                SELECT
                    ol.line_id,
                    STRING_AGG(
                        CONCAT_WS(' ', u2.first_name, u2.last_name),
                        ', ' ORDER BY u2.first_name, u2.last_name
                    ) AS operator_names
                FROM Operator_Line ol
                JOIN Users u2
                    ON ol.user_id = u2.user_id
                GROUP BY ol.line_id
            ) ops
                ON l.line_id = ops.line_id
        """

        params = [user_id, user_id]
        where = []

        if q_status == "active":
            where.append("l.active = TRUE")
        elif q_status == "inactive":
            where.append("l.active = FALSE")

        # fuzzy search
        if q_line_name:
            where.append("l.line_name ILIKE %s")
            params.append(f"%{q_line_name}%")

        if q_operator:
            where.append("COALESCE(ops.operator_names, '') ILIKE %s")
            params.append(f"%{q_operator}%")

        if q_created_by:
            where.append("CONCAT_WS(' ', u.first_name, u.last_name) ILIKE %s")
            params.append(f"%{q_created_by}%")

        # dropdown filters
        if q_line_name_select:
            where.append("l.line_name = %s")
            params.append(q_line_name_select)

        if q_operator_select:
            where.append("""
                EXISTS (
                    SELECT 1
                    FROM Operator_Line ol4
                    WHERE ol4.line_id = l.line_id
                      AND ol4.user_id = %s
                )
            """)
            params.append(int(q_operator_select))

        if q_created_by_select:
            where.append("l.created_by = %s")
            params.append(int(q_created_by_select))

       
        if where:
            sql += " WHERE " + " AND ".join(where)

        sql += """
            ORDER BY
                sort_mine ASC,
                l.line_id ASC
        """

        cur.execute(sql, params)
        lines = cur.fetchall()

        # ---------- dropdown options ----------
        cur.execute("""
            SELECT DISTINCT line_name
            FROM Lines
            ORDER BY line_name
        """)
        line_name_options = cur.fetchall()

        cur.execute("""
            SELECT DISTINCT
                u.user_id,
                CASE
                    WHEN COALESCE(u.first_name, '') <> '' OR COALESCE(u.last_name, '') <> ''
                    THEN CONCAT_WS(' ', u.first_name, u.last_name)
                    ELSE u.username
                END AS full_name
            FROM Users u
            JOIN Operator_Line ol ON u.user_id = ol.user_id
            ORDER BY full_name
        """)
        operator_options = cur.fetchall()

        cur.execute("""
            SELECT DISTINCT
                u.user_id,
                CASE
                    WHEN COALESCE(u.first_name, '') <> '' OR COALESCE(u.last_name, '') <> ''
                    THEN CONCAT_WS(' ', u.first_name, u.last_name)
                    ELSE u.username
                END AS full_name
            FROM Users u
            JOIN Lines l ON l.created_by = u.user_id
            ORDER BY full_name
        """)
        creator_options = cur.fetchall()

    finally:
        cur.close()

    return render_template(
        "line/operator_lines.html",
        lines=lines,

        line_name_filter=q_line_name or "",
        operator_filter=q_operator or "",
        created_by_filter=q_created_by or "",

        line_name_select_filter=q_line_name_select or "",
        operator_select_filter=q_operator_select or "",
        created_by_select_filter=q_created_by_select or "",

        
        status_filter=q_status,

        line_name_options=line_name_options,
        operator_options=operator_options,
        creator_options=creator_options
    )


#add line detail for operator seperately   
@operator_bp.get("/operator/lines/<int:line_id>")
@login_required
@role_required(constant.UserRole.OPERATOR.value)
def operator_line_detail(line_id):
    line = line_dao.get_line(line_id)

    if not line:
        flash("Line not found.", "danger")
        return redirect(url_for("operator.operator_lines"))

    traps = trap_dao.list_traps_by_line(line_id)
    operators = line_dao.list_operators_for_line(line_id)
    
# judge whether operator is main
    current_user_id = session.get("user_id")
    is_my_line = any(
        op["user_id"] == current_user_id
        for op in operators
    )


    return render_template(
        "line/operator_line_detail.html",
        line=line,
        traps=traps,
        operators=operators,
        is_my_line=is_my_line   # add for judge whether line is mine
    )