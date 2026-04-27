from traptrack.db import get_cursor
import traceback



def get_lines_for_operator(operator_id):
    """Get all lines for an operator"""

    with get_cursor() as cur:
        cur.execute(
            """
            SELECT l.line_id, l.line_name
            FROM Lines l
            JOIN Operator_Line ol ON l.line_id = ol.line_id
            WHERE ol.user_id = %s AND l.active = TRUE
            ORDER BY l.line_name
        """,
            (operator_id,),
        )
        return cur.fetchall()


def get_traps_by_line(line_id):
    """Get all traps for a line"""

    with get_cursor() as cur:
        cur.execute(
            """
            SELECT t.trap_id, t.trap_code, tt.trap_name
            FROM Traps t
            JOIN Trap_Type tt ON t.trap_type_id = tt.trap_type_id
            WHERE t.line_id = %s AND t.active = TRUE
            ORDER BY t.trap_code
        """,
            (line_id,),
        )
        return cur.fetchall()


def get_all_species():
    """Get all species (including inactive, for filter dropdowns)"""

    with get_cursor() as cur:
        cur.execute(
            "SELECT species_id, species_name FROM Species ORDER BY species_name"
        )
        return cur.fetchall()


def get_active_species():
    """Get active species only (for add forms)"""

    with get_cursor() as cur:
        cur.execute(
            "SELECT species_id, species_name, active FROM Species WHERE active = TRUE ORDER BY species_name"
        )
        return cur.fetchall()


def get_species_for_edit(current_species_id):
    """Get active species plus the current record's species (even if retired), for edit forms."""

    with get_cursor() as cur:
        cur.execute(
            """
            SELECT species_id, species_name, active FROM Species
            WHERE active = TRUE OR species_id = %s
            ORDER BY species_name
            """,
            (current_species_id,),
        )
        return cur.fetchall()


def get_all_statuses():
    """Get all statuses (active only, for add forms and filter dropdowns)"""

    with get_cursor() as cur:
        cur.execute("SELECT status_id, status_name, active FROM Status WHERE active = TRUE ORDER BY status_id")
        return cur.fetchall()


def get_statuses_for_edit(current_status_id):
    """Get active statuses plus the current record's status (even if retired), for edit forms."""

    with get_cursor() as cur:
        cur.execute(
            """
            SELECT status_id, status_name, active FROM Status
            WHERE active = TRUE OR status_id = %s
            ORDER BY status_id
            """,
            (current_status_id,),
        )
        return cur.fetchall()


def get_all_bait_types():
    """Get all bait types (active only, for add forms)"""

    with get_cursor() as cur:
        cur.execute("SELECT bait_id, bait_name, active FROM Bait_Type WHERE active = TRUE ORDER BY bait_name")
        return cur.fetchall()


def get_bait_types_for_edit(current_bait_id):
    """Get active bait types plus the current record's bait (even if retired), for edit forms."""

    with get_cursor() as cur:
        cur.execute(
            """
            SELECT bait_id, bait_name, active FROM Bait_Type
            WHERE active = TRUE OR bait_id = %s
            ORDER BY bait_name
            """,
            (current_bait_id,),
        )
        return cur.fetchall()


def get_all_conditions():
    """Get all conditions (active only, for add forms)"""

    with get_cursor() as cur:
        cur.execute(
            "SELECT condition_id, condition_name, active FROM Trap_Condition WHERE active = TRUE ORDER BY condition_id"
        )
        return cur.fetchall()


def get_conditions_for_edit(current_condition_id):
    """Get active conditions plus the current record's condition (even if retired), for edit forms."""

    with get_cursor() as cur:
        cur.execute(
            """
            SELECT condition_id, condition_name, active FROM Trap_Condition
            WHERE active = TRUE OR condition_id = %s
            ORDER BY condition_id
            """,
            (current_condition_id,),
        )
        return cur.fetchall()


def create_catch_record(
    trap_id,
    date_checked,
    operator_id,
    species_id,
    sex,
    maturity,
    status_id,
    rebaited,
    bait_id,
    condition_id,
    strikes,
    notes,
):
    """Create a new catch record"""

    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO Trap_Catches
                (trap_id, date_checked, operator_id, species_id, sex, maturity,
                 status_id, rebaited, bait_id, condition_id, strikes, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING catch_id
        """,
            (
                trap_id,
                date_checked,
                operator_id,
                species_id,
                sex or None,
                maturity or None,
                status_id,
                rebaited,
                bait_id,
                condition_id,
                strikes,
                notes or None,
            ),
        )
        row = cur.fetchone()
        return row["catch_id"] if row else None


def get_all_lines():
    """Get all lines"""

    with get_cursor() as cur:
        cur.execute("SELECT line_id, line_name FROM Lines ORDER BY line_name")
        return cur.fetchall()


def get_all_operators():
    """Get all operators for filter dropdown"""

    with get_cursor() as cur:
        cur.execute(
            """
            SELECT user_id, first_name || ' ' || last_name AS operator_name
            FROM Users
            WHERE role = 'Operator' AND active = TRUE
            ORDER BY first_name, last_name
            """
        )
        return cur.fetchall()


def update_catch_record(
    catch_id,
    date_checked,
    species_id,
    sex,
    maturity,
    status_id,
    rebaited,
    bait_id,
    condition_id,
    strikes,
    notes,
    updated_by,
):
    """Update an existing catch record"""

    with get_cursor() as cur:
        cur.execute(
            """
            UPDATE Trap_Catches
            SET date_checked = %s,
                species_id   = %s,
                sex          = %s,
                maturity     = %s,
                status_id    = %s,
                rebaited     = %s,
                bait_id      = %s,
                condition_id = %s,
                strikes      = %s,
                notes        = %s,
                updated_by   = %s,
                updated_at   = NOW()
            WHERE catch_id = %s
            """,
            (
                date_checked,
                species_id,
                sex,
                maturity,
                status_id,
                rebaited,
                bait_id,
                condition_id,
                strikes,
                notes,
                updated_by,
                catch_id,
            ),
        )


def get_catch_by_id(catch_id):
    """Get a single catch record with all details"""

    with get_cursor() as cur:
        cur.execute(
            """
            SELECT
                tc.catch_id,
                tc.date_checked,
                t.trap_code,
                tt.trap_name AS trap_type,
                l.line_name,
                tc.species_id,
                sp.species_name,
                tc.sex,
                tc.maturity,
                tc.status_id,
                st.status_name,
                tc.rebaited,
                tc.bait_id,
                bt.bait_name,
                tc.condition_id,
                cond.condition_name,
                tc.strikes,
                tc.notes,
                u.first_name || ' ' || u.last_name AS operator_name,
                tc.operator_id,
                tc.updated_at,
                uu.first_name || ' ' || uu.last_name AS updated_by_name,
                t.active AS trap_active,
                l.active AS line_active
            FROM Trap_Catches tc
            JOIN Traps t ON tc.trap_id = t.trap_id
            JOIN Trap_Type tt ON t.trap_type_id = tt.trap_type_id
            JOIN Lines l ON t.line_id = l.line_id
            JOIN Species sp ON tc.species_id = sp.species_id
            JOIN Status st ON tc.status_id = st.status_id
            JOIN Bait_Type bt ON tc.bait_id = bt.bait_id
            JOIN Trap_Condition cond ON tc.condition_id = cond.condition_id
            JOIN Users u ON tc.operator_id = u.user_id
            LEFT JOIN Users uu ON tc.updated_by = uu.user_id
            WHERE tc.catch_id = %s
            """,
            (catch_id,),
        )
        return cur.fetchone()


def get_trap_and_line_active(trap_id):
    """Return trap_active and line_active for a given trap."""
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT t.active AS trap_active, l.active AS line_active
            FROM Traps t
            JOIN Lines l ON t.line_id = l.line_id
            WHERE t.trap_id = %s
            """,
            (trap_id,),
        )
        return cur.fetchone()


def _chart_filters(line_id=None, date_from=None, date_to=None, prefix="tc"):
    """Return (where_clause, params) for optional chart filters."""
    clauses, params = [], []
    if line_id:
        clauses.append(f"t.line_id = %s")
        params.append(line_id)
    if date_from:
        clauses.append(f"{prefix}.date_checked >= %s")
        params.append(date_from)
    if date_to:
        clauses.append(f"{prefix}.date_checked <= %s")
        params.append(date_to)
    where = (" AND " + " AND ".join(clauses)) if clauses else ""
    return where, params


def get_chart_summary_stats(line_id=None, date_from=None, date_to=None):
    """Overall summary: total records, total catches, traps checked, operators active."""
    extra, params = _chart_filters(line_id, date_from, date_to)
    join = "JOIN Traps t ON tc.trap_id = t.trap_id" if line_id else ""
    with get_cursor() as cur:
        cur.execute(f"""
            SELECT
                COUNT(*)                   AS total_records,
                COALESCE(SUM(tc.strikes),0) AS total_catches,
                COUNT(DISTINCT tc.trap_id) AS traps_checked,
                COUNT(DISTINCT tc.operator_id) AS active_operators
            FROM Trap_Catches tc
            {join}
            WHERE 1=1 {extra}
        """, params)
        return cur.fetchone()


def get_chart_species_by_line(date_from=None, date_to=None):
    """Catches per species per line – for stacked bar chart."""
    extra, params = _chart_filters(date_from=date_from, date_to=date_to)
    with get_cursor() as cur:
        cur.execute(f"""
            SELECT l.line_name, sp.species_name, SUM(tc.strikes) AS total
            FROM Trap_Catches tc
            JOIN Traps t    ON tc.trap_id    = t.trap_id
            JOIN Lines l    ON t.line_id     = l.line_id
            JOIN Species sp ON tc.species_id = sp.species_id
            WHERE tc.strikes > 0 AND sp.species_name != 'None' {extra}
            GROUP BY l.line_name, sp.species_name
            ORDER BY l.line_name, total DESC
        """, params)
        return cur.fetchall()


def get_chart_catches_by_species(line_id=None, date_from=None, date_to=None):
    """Total catches per species, excluding 'None'."""
    extra, params = _chart_filters(line_id, date_from, date_to)
    join = "JOIN Traps t ON tc.trap_id = t.trap_id" if line_id else ""
    with get_cursor() as cur:
        cur.execute(f"""
            SELECT sp.species_name, SUM(tc.strikes) AS total
            FROM Trap_Catches tc
            {join}
            JOIN Species sp ON tc.species_id = sp.species_id
            WHERE tc.strikes > 0 AND sp.species_name != 'None' {extra}
            GROUP BY sp.species_name
            ORDER BY total DESC
        """, params)
        return cur.fetchall()


def get_chart_catches_by_line(date_from=None, date_to=None):
    """Total catches per trap line."""
    extra, params = _chart_filters(date_from=date_from, date_to=date_to)
    with get_cursor() as cur:
        cur.execute(f"""
            SELECT l.line_name, SUM(tc.strikes) AS total
            FROM Trap_Catches tc
            JOIN Traps t ON tc.trap_id = t.trap_id
            JOIN Lines l ON t.line_id  = l.line_id
            WHERE tc.strikes > 0 {extra}
            GROUP BY l.line_name
            ORDER BY total DESC
        """, params)
        return cur.fetchall()


def get_chart_catches_by_month(line_id=None, date_from=None, date_to=None):
    """Monthly catch totals for the past 12 months (or filtered range).
    Months with checks but zero catches are included (shown as 0).
    """
    from datetime import datetime
    extra, params = _chart_filters(line_id, date_from, date_to)
    join = "JOIN Traps t ON tc.trap_id = t.trap_id" if line_id else ""
    date_floor = "" if date_from else "AND tc.date_checked >= NOW() - INTERVAL '12 months'"
    with get_cursor() as cur:
        cur.execute(f"""
            SELECT TO_CHAR(tc.date_checked, 'YYYY-MM') AS month,
                   COALESCE(SUM(tc.strikes), 0) AS total
            FROM Trap_Catches tc
            {join}
            WHERE 1=1 {date_floor} {extra}
            GROUP BY month
            ORDER BY month
        """, params)
        rows = cur.fetchall()

    # Fill bounds: use filter range if given so chart matches the title.
    # No date_from → use first data month; no date_to → use current month.
    today = datetime.today()
    if date_from:
        try:
            fill_start = datetime.strptime(date_from[:7], "%Y-%m")
        except ValueError:
            fill_start = datetime.strptime(rows[0]["month"], "%Y-%m") if rows else today.replace(day=1)
    else:
        fill_start = datetime.strptime(rows[0]["month"], "%Y-%m") if rows else today.replace(day=1)

    if date_to:
        try:
            fill_end = datetime.strptime(date_to[:7], "%Y-%m")
        except ValueError:
            fill_end = today.replace(day=1)
    else:
        fill_end = today.replace(day=1)

    if not rows:
        return []

    data = {r["month"]: r["total"] for r in rows}
    result, y, m = [], fill_start.year, fill_start.month
    while (y, m) <= (fill_end.year, fill_end.month):
        key = f"{y:04d}-{m:02d}"
        result.append({"month": key, "total": data.get(key, 0)})
        m += 1
        if m > 12:
            m, y = 1, y + 1
    return result


def get_chart_catches_by_day(line_id=None, date_from=None, date_to=None):
    """Daily catch totals. Used when the visible span is ≤ 35 days."""
    from datetime import datetime, timedelta
    extra, params = _chart_filters(line_id, date_from, date_to)
    join = "JOIN Traps t ON tc.trap_id = t.trap_id" if line_id else ""
    date_floor = "" if date_from else "AND tc.date_checked >= DATE_TRUNC('month', NOW())"
    with get_cursor() as cur:
        cur.execute(f"""
            SELECT TO_CHAR(tc.date_checked, 'YYYY-MM-DD') AS day,
                   COALESCE(SUM(tc.strikes), 0) AS total
            FROM Trap_Catches tc
            {join}
            WHERE 1=1 {date_floor} {extra}
            GROUP BY day
            ORDER BY day
        """, params)
        rows = cur.fetchall()

    # Fill bounds: use filter range when given so the chart matches the title exactly.
    # No date_from → start from first data day; no date_to → end at today.
    today = datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)
    if date_from:
        try:
            fill_start = datetime.strptime(date_from, "%Y-%m-%d")
        except ValueError:
            fill_start = datetime.strptime(rows[0]["day"], "%Y-%m-%d") if rows else today
    else:
        fill_start = datetime.strptime(rows[0]["day"], "%Y-%m-%d") if rows else today

    if date_to:
        try:
            fill_end = datetime.strptime(date_to, "%Y-%m-%d")
        except ValueError:
            fill_end = today
    else:
        fill_end = today

    if not rows:
        data = {}
    else:
        data = {r["day"]: r["total"] for r in rows}

    result, cur_date = [], fill_start
    while cur_date <= fill_end:
        key = cur_date.strftime("%Y-%m-%d")
        result.append({"day": key, "total": data.get(key, 0)})
        cur_date += timedelta(days=1)
    return result


def get_chart_status_distribution(line_id=None, date_from=None, date_to=None):
    """Count of catch records grouped by trap status."""
    extra, params = _chart_filters(line_id, date_from, date_to)
    join = "JOIN Traps t ON tc.trap_id = t.trap_id" if line_id else ""
    with get_cursor() as cur:
        cur.execute(f"""
            SELECT st.status_name, COUNT(*) AS total
            FROM Trap_Catches tc
            {join}
            JOIN Status st ON tc.status_id = st.status_id
            WHERE 1=1 {extra}
            GROUP BY st.status_name
            ORDER BY total DESC
        """, params)
        return cur.fetchall()


def list_catch_records(line_id=None, species_id=None, date_from=None, date_to=None):
    """List all catch records"""

    with get_cursor() as cur:
        sql = """
            SELECT
                tc.catch_id,
                tc.date_checked,
                t.trap_code,
                l.line_name,
                sp.species_name,
                tc.sex,
                tc.maturity,
                st.status_name,
                tc.rebaited,
                bt.bait_name,
                cond.condition_name,
                tc.strikes,
                tc.notes,
                u.first_name || ' ' || u.last_name AS operator_name,
                tc.operator_id
            FROM Trap_Catches tc
            JOIN Traps t ON tc.trap_id = t.trap_id
            JOIN Lines l ON t.line_id = l.line_id
            JOIN Species sp ON tc.species_id = sp.species_id
            JOIN Status st ON tc.status_id = st.status_id
            JOIN Bait_Type bt ON tc.bait_id = bt.bait_id
            JOIN Trap_Condition cond ON tc.condition_id = cond.condition_id
            JOIN Users u ON tc.operator_id = u.user_id
            WHERE 1=1
        """
        params = []
        if line_id:
            sql += " AND t.line_id = %s"
            params.append(line_id)
        if species_id:
            sql += " AND tc.species_id = %s"
            params.append(species_id)
        if date_from:
            sql += " AND tc.date_checked >= %s"
            params.append(date_from)
        if date_to:
            sql += " AND tc.date_checked <= %s"
            params.append(date_to)
        sql += " ORDER BY tc.date_checked DESC"
        cur.execute(sql, params)
        return cur.fetchall()


def list_catch_records_page(
    line_id=None,
    trap_code=None,
    species_id=None,
    status_id=None,
    operator_id=None,
    date_from=None,
    date_to=None,
    page=1,
    page_size=15,
):
    """List catch records with pagination. Returns {page, total, data}."""

    with get_cursor() as cur:
        base_joins = """
            FROM Trap_Catches tc
            JOIN Traps t ON tc.trap_id = t.trap_id
            JOIN Lines l ON t.line_id = l.line_id
            JOIN Species sp ON tc.species_id = sp.species_id
            JOIN Status st ON tc.status_id = st.status_id
            JOIN Bait_Type bt ON tc.bait_id = bt.bait_id
            JOIN Trap_Condition cond ON tc.condition_id = cond.condition_id
            JOIN Users u ON tc.operator_id = u.user_id
            WHERE 1=1
        """
        params = []
        filters = ""
        if line_id:
            filters += " AND t.line_id = %s"
            params.append(line_id)
        if trap_code:
            filters += " AND t.trap_code ILIKE %s"
            params.append(f"%{trap_code}%")
        if species_id:
            filters += " AND tc.species_id = %s"
            params.append(species_id)
        if status_id:
            filters += " AND tc.status_id = %s"
            params.append(status_id)
        if date_from:
            filters += " AND tc.date_checked >= %s"
            params.append(date_from)
        if date_to:
            filters += " AND tc.date_checked <= %s"
            params.append(date_to)
        if operator_id:
            filters += " AND tc.operator_id = %s"
            params.append(operator_id)

        cur.execute(f"SELECT COUNT(*) AS cnt {base_joins}{filters}", params)
        total_rows = cur.fetchone()["cnt"] or 0
        total_pages = max(1, (total_rows + page_size - 1) // page_size)
        page = max(1, min(page, total_pages))
        offset = (page - 1) * page_size

        cur.execute(
            f"""
            SELECT
                tc.catch_id,
                tc.date_checked,
                t.trap_code,
                l.line_name,
                sp.species_name,
                tc.sex,
                tc.maturity,
                st.status_name,
                tc.rebaited,
                bt.bait_name,
                cond.condition_name,
                tc.strikes,
                tc.notes,
                u.first_name || ' ' || u.last_name AS operator_name,
                tc.operator_id,
                t.active AS trap_active,
                l.active AS line_active
            {base_joins}{filters}
            ORDER BY tc.date_checked DESC
            LIMIT %s OFFSET %s
        """,
            params + [page_size, offset],
        )

        return {"page": page, "total": total_pages, "data": cur.fetchall()}


def get_recent_catch_activity_by_operator_id(operator_id: int, limit: int = 10):
    """
    Return recent trap catch activity for one operator.

    Output fields:
    - action_type
    - activity_date
    - trap_reference
    - notes
    """
    try:
        with get_cursor() as cur:
            cur.execute(
                """
                SELECT
                    CASE
                        WHEN tc.updated_at IS NOT NULL THEN 'Updated catch record'
                        ELSE 'Added catch record'
                    END AS action_type,
                    COALESCE(tc.updated_at, tc.date_checked, tc.created_at) AS activity_date,
                    t.trap_code AS trap_reference,
                    tc.notes
                FROM Trap_Catches tc
                JOIN Traps t ON tc.trap_id = t.trap_id
                WHERE tc.operator_id = %s
                  AND tc.active = TRUE
                ORDER BY COALESCE(tc.updated_at, tc.date_checked, tc.created_at) DESC
                LIMIT %s
                """,
                [operator_id, limit],
            )
            return cur.fetchall() or []
    except Exception as e:
        print("get_recent_catch_activity_by_operator_id error:", e)
        traceback.print_exc()
        return []

    def count_catch_records_by_operator(operator_id):
        """
        Count active trap catch records created by one operator.
        """
    with get_cursor() as cur:
        cur.execute("""
            SELECT COUNT(*) AS cnt
            FROM Trap_Catches
            WHERE operator_id = %s
              AND active = TRUE
        """, [operator_id])
        row = cur.fetchone()
        return row["cnt"] if row else 0


def get_recent_catch_records_for_operator(operator_id, limit=5):
    """
    Return recent catch records for operator home page.

    Output fields:
    - catch_id
    - date_checked
    - trap_code
    - line_name
    - species_name
    - status_name
    - bait_name
    - notes
    """
    with get_cursor() as cur:
        cur.execute("""
            SELECT
                tc.catch_id,
                tc.date_checked,
                t.trap_code,
                l.line_name,
                sp.species_name,
                st.status_name,
                bt.bait_name,
                tc.notes
            FROM Trap_Catches tc
            JOIN Traps t ON tc.trap_id = t.trap_id
            JOIN Lines l ON t.line_id = l.line_id
            JOIN Species sp ON tc.species_id = sp.species_id
            JOIN Status st ON tc.status_id = st.status_id
            JOIN Bait_Type bt ON tc.bait_id = bt.bait_id
            WHERE tc.operator_id = %s
              AND tc.active = TRUE
            ORDER BY tc.date_checked DESC, tc.catch_id DESC
            LIMIT %s
        """, [operator_id, limit])
        return cur.fetchall() or []