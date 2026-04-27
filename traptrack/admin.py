from flask import render_template, redirect, url_for, session

from .user import login_required, role_required

from traptrack import constant, db

"""
Admin routes for the Flask web application.
"""


def register_routes(app):
    @app.get("/admin/home")
    @login_required
    @role_required(constant.UserRole.ADMIN.value)
    def admin_home():
        if session.get("role") != constant.UserRole.ADMIN.value:
            return redirect(url_for("access_denied"))

        stats = {
            "total_users": 0,
            "total_lines": 0,
            "total_traps": 0,
            "total_records": 0,
            "total_operators": 0,
            "total_observers": 0,
        }

        recent_records = []
        summary_cards = []

        cur = db.get_cursor()
        try:
            # Total users
            cur.execute("""
                SELECT COUNT(*) AS cnt
                FROM Users
            """)
            stats["total_users"] = cur.fetchone()["cnt"] or 0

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

            # Total trap catch records
            cur.execute("""
                SELECT COUNT(*) AS cnt
                FROM Trap_Catches
            """)
            stats["total_records"] = cur.fetchone()["cnt"] or 0

            # Total active operators
            cur.execute("""
                SELECT COUNT(*) AS cnt
                FROM Users
                WHERE role = %s
                  AND active = TRUE
            """, (constant.UserRole.OPERATOR.value,))
            stats["total_operators"] = cur.fetchone()["cnt"] or 0

            # Total active observers
            cur.execute("""
                SELECT COUNT(*) AS cnt
                FROM Users
                WHERE role = %s
                  AND active = TRUE
            """, (constant.UserRole.OBSERVER.value,))
            stats["total_observers"] = cur.fetchone()["cnt"] or 0

            # Recent system activity (recent trap catch records)
            cur.execute("""
                SELECT
                    tc.catch_id,
                    tc.date_checked,
                    t.trap_code,
                    l.line_name,
                    s.species_name,
                    st.status_name,
                    tc.notes,
                    (u.first_name || ' ' || u.last_name) AS operator_name
                FROM Trap_Catches tc
                JOIN Traps t
                    ON tc.trap_id = t.trap_id
                JOIN Lines l
                    ON t.line_id = l.line_id
                JOIN Species s
                    ON tc.species_id = s.species_id
                JOIN Status st
                    ON tc.status_id = st.status_id
                JOIN Users u
                    ON tc.operator_id = u.user_id
                ORDER BY tc.date_checked DESC, tc.catch_id DESC
                LIMIT 5
            """)
            recent_records = cur.fetchall() or []

            # Summary cards:
            # 1) line with most traps
            # 2) line with most catch records
            # 3) most recent active line created
            cur.execute("""
                SELECT
                    l.line_name,
                    COUNT(t.trap_id) AS trap_count
                FROM Lines l
                LEFT JOIN Traps t
                    ON l.line_id = t.line_id
                WHERE l.active = TRUE
                GROUP BY l.line_id, l.line_name
                ORDER BY trap_count DESC, l.line_name ASC
                LIMIT 1
            """)
            top_trap_line = cur.fetchone()

            if top_trap_line:
                summary_cards.append({
                    "title": "Most Equipped Line",
                    "description": f"{top_trap_line['line_name']} currently has the highest number of recorded traps.",
                    "value": top_trap_line["trap_count"],
                })

            cur.execute("""
                SELECT
                    l.line_name,
                    COUNT(tc.catch_id) AS catch_count
                FROM Lines l
                LEFT JOIN Traps t
                    ON l.line_id = t.line_id
                LEFT JOIN Trap_Catches tc
                    ON t.trap_id = tc.trap_id
                WHERE l.active = TRUE
                GROUP BY l.line_id, l.line_name
                ORDER BY catch_count DESC, l.line_name ASC
                LIMIT 1
            """)
            top_catch_line = cur.fetchone()

            if top_catch_line:
                summary_cards.append({
                    "title": "Most Active Line",
                    "description": f"{top_catch_line['line_name']} currently has the highest number of trap catch records.",
                    "value": top_catch_line["catch_count"],
                })

            cur.execute("""
                SELECT
                    line_name,
                    created_at
                FROM Lines
                WHERE active = TRUE
                ORDER BY created_at DESC, line_id DESC
                LIMIT 1
            """)
            latest_line = cur.fetchone()

            if latest_line:
                summary_cards.append({
                    "title": "Latest Active Line",
                    "description": f"{latest_line['line_name']} is the most recently created active line in the system.",
                    "value": "New",
                })

        except Exception as e:
            print("admin_home query error:", e)

        finally:
            cur.close()

        return render_template(
            "auth/admin_home.html",
            stats=stats,
            recent_records=recent_records,
            summary_cards=summary_cards,
        )