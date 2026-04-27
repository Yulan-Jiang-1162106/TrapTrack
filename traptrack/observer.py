from flask import Blueprint, render_template, request, session, abort

from traptrack import constant, db
from traptrack.dao import user_dao, line_dao, trap_dao
from .user import login_required, role_required

"""
Home routes for observer role.
"""

observer_bp = Blueprint("observer", __name__)


@observer_bp.route("/observer/home")
@login_required
@role_required(constant.UserRole.OBSERVER.value)
def observer_home():
    user_id = session.get("user_id")
    user = user_dao.get_user_by_id(user_id) if user_id else None
    profile_progress = user_dao.get_profile_progress(user_id) if user_id else 0

    stats = {
        "total_lines": 0,
        "total_traps": 0,
        "total_records": 0,
    }
    recent_records = []
    summary_cards = []

    cur = db.get_cursor()
    try:
        # Total active lines
        cur.execute("""
            SELECT COUNT(*) AS cnt
            FROM Lines
            WHERE active = TRUE
        """)
        stats["total_lines"] = cur.fetchone()["cnt"] or 0

        # Total active traps
        cur.execute("""
            SELECT COUNT(*) AS cnt
            FROM Traps
            WHERE active = TRUE
        """)
        stats["total_traps"] = cur.fetchone()["cnt"] or 0

        # Total active trap catch records
        cur.execute("""
            SELECT COUNT(*) AS cnt
            FROM Trap_Catches
            WHERE active = TRUE
        """)
        stats["total_records"] = cur.fetchone()["cnt"] or 0

        # Recent active trap catch records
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
            WHERE tc.active = TRUE
            ORDER BY tc.date_checked DESC, tc.catch_id DESC
            LIMIT 5
        """)
        recent_records = cur.fetchall() or []

        # Summary cards: top 3 active lines by active catch record count
        cur.execute("""
            SELECT
                l.line_name,
                COUNT(tc.catch_id) AS catch_count
            FROM Lines l
            LEFT JOIN Traps t
                ON l.line_id = t.line_id
            LEFT JOIN Trap_Catches tc
                ON t.trap_id = tc.trap_id
               AND tc.active = TRUE
            WHERE l.active = TRUE
            GROUP BY l.line_id, l.line_name
            ORDER BY catch_count DESC, l.line_name ASC
            LIMIT 3
        """)
        top_lines = cur.fetchall() or []

        if top_lines:
            summary_cards = [
                {
                    "title": row["line_name"],
                    "description": "Trap catch records linked to this line.",
                    "value": row["catch_count"],
                }
                for row in top_lines
            ]

    finally:
        cur.close()

    if not summary_cards:
        summary_cards = [
            {
                "title": "Trap Lines",
                "description": "Active lines currently available in the system.",
                "value": stats["total_lines"],
            },
            {
                "title": "Active Traps",
                "description": "Trap locations currently recorded.",
                "value": stats["total_traps"],
            },
            {
                "title": "Catch Records",
                "description": "Total active trap catch records stored in the system.",
                "value": stats["total_records"],
            },
        ]

    return render_template(
        "auth/observer_home.html",
        user=user,
        stats=stats,
        profile_progress=profile_progress,
        recent_records=recent_records,
        summary_cards=summary_cards,
    )


@observer_bp.route("/observer/lines")
@login_required
@role_required("Observer")
def observer_lines():
    q_line_name_select = (request.args.get("line_name_select") or "").strip() or None
    q_operator_select = (request.args.get("operator_select") or "").strip() or None
    q_created_by_select = (request.args.get("created_by_select") or "").strip() or None
    q_status = (request.args.get("status") or "").strip() or None

    lines = line_dao.list_lines_for_observer(
        line_name=q_line_name_select,
        operator_id=q_operator_select,
        created_by_id=q_created_by_select,
        status=q_status
    )

    line_name_options = line_dao.list_line_name_options()
    operator_options = line_dao.list_operator_options()
    creator_options = line_dao.list_creator_options()

    return render_template(
        "line/observer_lines.html",
        lines=lines,
        line_name_options=line_name_options,
        operator_options=operator_options,
        creator_options=creator_options,
        line_name_select_filter=q_line_name_select or "",
        operator_select_filter=q_operator_select or "",
        created_by_select_filter=q_created_by_select or "",
        status_filter=q_status or ""
    )


@observer_bp.route("/observer/lines/<int:line_id>")
@login_required
@role_required("Observer")
def observer_line_detail(line_id):
    line = line_dao.get_line_by_id(line_id)

    if not line:
        abort(404)

    traps = trap_dao.get_traps_by_line_id(line_id, include_inactive=True)

    return render_template(
        "line/observer_line_detail.html",
        line=line,
        traps=traps,
        operators=line_dao.list_operators_for_line(line_id)
    )