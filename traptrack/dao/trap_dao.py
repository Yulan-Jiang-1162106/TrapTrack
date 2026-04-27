import traceback
import re
from traptrack import db
import math
from types import SimpleNamespace


"""
This module contains all database operations related to traps, including:
- view traps
- add a new trap
- edit trap
- retire trap
"""


def get_all_traps():
    """
    Retrieve all trap records with their trap type and related line details.
    """
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute("""
            SELECT
                t.trap_id,
                t.trap_code,
                t.trap_type_id,
                tt.trap_name,
                t.line_id,
                l.line_name,
                l.boundary_geojson,
                l.track_geojson,
                l.center_latitude,
                l.center_longitude,
                t.latitude,
                t.longitude,
                t.active,
                t.created_at
            FROM public.traps t
            JOIN public.trap_type tt
              ON t.trap_type_id = tt.trap_type_id
            JOIN public.lines l
              ON t.line_id = l.line_id
            ORDER BY l.line_name ASC, t.created_at DESC, t.trap_id DESC
        """)
        return cursor.fetchall() or []
    except Exception as e:
        print("get_all_traps error:", e)
        traceback.print_exc()
        return []
    finally:
        if cursor:
            cursor.close()


def _get_all_lines():
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute("""
            SELECT line_id, line_name
            FROM public.lines
            ORDER BY line_name ASC
        """)
        return cursor.fetchall() or []
    finally:
        if cursor:
            cursor.close()


def list_active_lines():
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute("""
            SELECT
                line_id,
                line_name
            FROM public.lines
            WHERE active = TRUE
            ORDER BY line_name ASC
        """)
        return cursor.fetchall() or []
    except Exception as e:
        print("list_active_lines error:", e)
        traceback.print_exc()
        return []
    finally:
        if cursor:
            cursor.close()


def get_line_by_id(line_id):
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute("""
            SELECT
                line_id,
                line_name,
                boundary_geojson,
                track_geojson,
                center_latitude,
                center_longitude
            FROM public.lines
            WHERE line_id = %s
        """, (line_id,))
        return cursor.fetchone()
    except Exception as e:
        print("get_line_by_id error:", e)
        traceback.print_exc()
        return None
    finally:
        if cursor:
            cursor.close()


def get_all_line_map_data(line_id=None):
    cursor = None
    try:
        cursor = db.get_cursor()
        sql = """
            SELECT
                line_id,
                line_name,
                boundary_geojson,
                track_geojson,
                center_latitude,
                center_longitude
            FROM public.lines
        """
        params = []
        if line_id is not None:
            sql += " WHERE line_id = %s"
            params.append(line_id)
        sql += " ORDER BY line_name ASC"
        cursor.execute(sql, tuple(params))
        return cursor.fetchall() or []
    except Exception as e:
        print("get_all_line_map_data error:", e)
        traceback.print_exc()
        return []
    finally:
        if cursor:
            cursor.close()


# def get_traps_by_line_id(line_id):
#     cursor = None
#     try:
#         cursor = db.get_cursor()
#         cursor.execute("""
#             SELECT
#                 t.trap_id,
#                 t.trap_code,
#                 t.trap_type_id,
#                 tt.trap_name,
#                 t.line_id,
#                 l.line_name,
#                 l.boundary_geojson,
#                 l.track_geojson,
#                 l.center_latitude,
#                 l.center_longitude,
#                 t.latitude,
#                 t.longitude,
#                 t.active,
#                 t.created_at
#             FROM public.traps t
#             JOIN public.trap_type tt
#               ON t.trap_type_id = tt.trap_type_id
#             JOIN public.lines l
#               ON t.line_id = l.line_id
#             WHERE t.line_id = %s
#             ORDER BY t.created_at DESC, t.trap_id DESC
#         """, (line_id,))
#         return cursor.fetchall() or []
#     except Exception as e:
#         print("get_traps_by_line_id error:", e)
#         traceback.print_exc()
#         return []
#     finally:
#         if cursor:
#             cursor.close()



def get_traps_by_line_id(line_id, include_inactive=False):

    sql = """
        SELECT
            t.trap_id,
            t.trap_code,
            t.line_id,
            l.line_name,

            t.trap_type_id,
            tt.trap_name AS trap_type,

            t.created_by,

            COALESCE(
                CONCAT_WS(' ', u.first_name, u.last_name),
                'Unknown'
            ) AS created_by_name,

            t.created_at,
            t.latitude,
            t.longitude,
            t.active

        FROM Traps t

        LEFT JOIN Trap_Type tt
            ON t.trap_type_id = tt.trap_type_id

        LEFT JOIN Lines l
            ON t.line_id = l.line_id

        LEFT JOIN Users u
            ON t.created_by = u.user_id

        WHERE t.line_id = %s
    """

    params = [line_id]

    if not include_inactive:
        sql += " AND t.active = TRUE"

    sql += " ORDER BY t.trap_code"

    with db.get_cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()

# changed by frank 
def list_traps_by_line(line_id):
    return get_traps_by_line_id(line_id, include_inactive=True)

def get_trap_by_id(trap_id):
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute("""
            SELECT
                t.trap_id,
                t.trap_code,
                t.trap_type_id,
                tt.trap_name,
                t.line_id,
                l.line_name,
                l.boundary_geojson,
                l.track_geojson,
                l.center_latitude,
                l.center_longitude,
                t.latitude,
                t.longitude,
                t.active,
                t.created_at
            FROM public.traps t
            JOIN public.trap_type tt
              ON t.trap_type_id = tt.trap_type_id
            JOIN public.lines l
              ON t.line_id = l.line_id
            WHERE t.trap_id = %s
        """, (trap_id,))
        return cursor.fetchone()
    except Exception as e:
        print("get_trap_by_id error:", e)
        traceback.print_exc()
        return None
    finally:
        if cursor:
            cursor.close()

def list_traps_page(line_id=None, trap_code=None, line_name=None, status=None, trap_type=None, page=1, page_size=10):
    """
    Retrieve trap records with optional filters and pagination.

    Args:
        line_id: Optional line ID filter.
        trap_code: Optional partial trap code search.
        line_name: Optional partial line name search.
        status: Optional trap status filter ("Active" or "Retired").
        trap_type: Optional trap type name filter.
        page: Current page number.
        page_size: Number of records per page.

    Returns:
        A SimpleNamespace with:
            - data: current page records
            - page: current page number
            - total: total number of pages
            - total_count: total number of matching records
    """
    cursor = None
    try:
        cursor = db.get_cursor()

        conditions = []
        params = []

        if line_id is not None:
            conditions.append("t.line_id = %s")
            params.append(line_id)

        if trap_code:
            conditions.append("LOWER(t.trap_code) LIKE %s")
            params.append(f"%{trap_code.lower()}%")

        if line_name:
            conditions.append("LOWER(l.line_name) LIKE %s")
            params.append(f"%{line_name.lower()}%")

        if trap_type:
            conditions.append("tt.trap_name = %s")
            params.append(trap_type)

        if status == "Active":
            conditions.append("t.active = TRUE")
        elif status == "Retired":
            conditions.append("t.active = FALSE")

        where_sql = ""
        if conditions:
            where_sql = " WHERE " + " AND ".join(conditions)

        count_sql = f"""
            SELECT COUNT(*) AS total_count
            FROM public.traps t
            JOIN public.trap_type tt
              ON t.trap_type_id = tt.trap_type_id
            JOIN public.lines l
              ON t.line_id = l.line_id
            {where_sql}
        """
        cursor.execute(count_sql, tuple(params))
        total_count = cursor.fetchone()["total_count"]

        total_pages = math.ceil(total_count / page_size) if total_count else 1
        offset = (page - 1) * page_size

        data_sql = f"""
            SELECT
                t.trap_id,
                t.trap_code,
                t.trap_type_id,
                tt.trap_name,
                t.line_id,
                l.line_name,
                l.boundary_geojson,
                l.track_geojson,
                l.center_latitude,
                l.center_longitude,
                t.latitude,
                t.longitude,
                t.active,
                t.created_at
            FROM public.traps t
            JOIN public.trap_type tt
              ON t.trap_type_id = tt.trap_type_id
            JOIN public.lines l
              ON t.line_id = l.line_id
            {where_sql}
            ORDER BY l.line_name ASC, t.created_at DESC, t.trap_id DESC
            LIMIT %s OFFSET %s
        """
        cursor.execute(data_sql, tuple(params + [page_size, offset]))
        data = cursor.fetchall() or []

        return SimpleNamespace(
            data=data,
            page=page,
            total=total_pages,
            total_count=total_count,
        )

    except Exception as e:
        print("list_traps_page error:", e)
        traceback.print_exc()
        return SimpleNamespace(
            data=[],
            page=page,
            total=1,
            total_count=0,
        )
    finally:
        if cursor:
            cursor.close()



def trap_code_exists(trap_code):
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute("""
            SELECT trap_id
            FROM public.traps
            WHERE trap_code = %s
        """, (trap_code,))
        return cursor.fetchone() is not None
    except Exception as e:
        print("trap_code_exists error:", e)
        traceback.print_exc()
        return False
    finally:
        if cursor:
            cursor.close()


def get_trap_by_code(trap_code):
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute("""
            SELECT
                trap_id,
                trap_code,
                line_id
            FROM public.traps
            WHERE LOWER(trap_code) = LOWER(%s)
            LIMIT 1
        """, (trap_code,))
        return cursor.fetchone()
    except Exception as e:
        print("get_trap_by_code error:", e)
        traceback.print_exc()
        return None
    finally:
        if cursor:
            cursor.close()


def get_all_trap_types():
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute("""
            SELECT
                trap_type_id,
                trap_name
            FROM public.trap_type
            ORDER BY trap_name ASC
        """)
        return cursor.fetchall() or []
    except Exception as e:
        print("get_all_trap_types error:", e)
        traceback.print_exc()
        return []
    finally:
        if cursor:
            cursor.close()


def list_trap_types():
    return get_all_trap_types()


def create_trap(trap_code, trap_type_id, line_id, latitude, longitude, active=True, created_by=None):
    conn = None
    cursor = None
    try:
        conn = db.get_db()
        cursor = db.get_cursor()
        cursor.execute("""
            INSERT INTO public.traps (
                trap_code,
                trap_type_id,
                line_id,
                latitude,
                longitude,
                active,
                created_by
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING trap_id
        """, (trap_code, trap_type_id, line_id, latitude, longitude, active, created_by))

        row = cursor.fetchone()
        conn.commit()
        return row["trap_id"] if row else None

    except Exception as e:
        print("create_trap error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return None

    finally:
        if cursor:
            cursor.close()


def update_trap(trap_id, trap_code, trap_type_id, latitude, longitude):
    conn = None
    cursor = None
    try:
        conn = db.get_db()
        cursor = db.get_cursor()
        cursor.execute("""
            UPDATE public.traps
            SET
                trap_code = %s,
                trap_type_id = %s,
                latitude = %s,
                longitude = %s
            WHERE trap_id = %s
        """, (trap_code, trap_type_id, latitude, longitude, trap_id))

        conn.commit()
        return True

    except Exception as e:
        print("update_trap error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return False

    finally:
        if cursor:
            cursor.close()

# changed by frank
def set_trap_active(trap_id, active):
    conn = None
    cursor = None
    try:
        conn = db.get_db()
        cursor = db.get_cursor()
        cursor.execute("""
            UPDATE public.traps
            SET
                active = %s,
                retired_by_line = FALSE
            WHERE trap_id = %s
        """, (active, trap_id))

        conn.commit()
        return True
    except Exception as e:
        print("set_trap_active error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return False
    finally:
        if cursor:
            cursor.close()


def suggest_trap_code(line_id):
    try:
        return get_next_trap_code_for_line(line_id) or ""
    except Exception as e:
        print("suggest_trap_code error:", e)
        traceback.print_exc()
        return ""


def get_next_trap_code_for_line(line_id):
    line = get_line_by_id(line_id)
    if not line:
        return None

    line_name = (line["line_name"] or "").strip()
    if not line_name:
        return None

    like_pattern = f"{line_name}-%"

    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT MAX(CAST(SUBSTRING(trap_code FROM '([0-9]+)$') AS INTEGER)) AS max_num
            FROM public.traps
            WHERE line_id = %s
              AND trap_code LIKE %s
              AND trap_code ~ %s
        """, (line_id, like_pattern, rf'^{re.escape(line_name)}-[0-9]+$'))
        row = cursor.fetchone()

    next_num = (row["max_num"] or 0) + 1
    return f"{line_name}-{next_num:03d}"




# add for trap table when admin lines
def get_trap(trap_id):

    sql = """
        SELECT
            trap_id,
            trap_code,
            line_id,
            trap_type_id,
            created_at,
            latitude,
            longitude,
            active
        FROM Traps
        WHERE trap_id=%s
    """

    with db.get_cursor() as cursor:

        cursor.execute(sql,[trap_id])

        return cursor.fetchone()
    
    # add for trap table when admin lines

def update_trap_active(trap_id, active):
    sql = """
        UPDATE Traps
        SET
            active = %s,
            retired_by_line = FALSE
        WHERE trap_id = %s
    """

    with db.get_cursor() as cursor:
        cursor.execute(sql, [active, trap_id])


# add new function by frank，retire line and auto retire all traps belong to this line
def retire_traps_by_line_id(line_id):
    sql = """
        UPDATE Traps
        SET 
            active = FALSE,
            retired_by_line = TRUE
        WHERE line_id = %s
          AND active = TRUE
    """

    with db.get_cursor() as cursor:
        cursor.execute(sql, [line_id])
        
# add new function by frank，reactivate all traps belong to this retired line when it is activated again
def reactivate_traps_by_line_id(line_id):
    sql = """
        UPDATE Traps
        SET 
            active = TRUE,
            retired_by_line = FALSE
        WHERE line_id = %s
          AND retired_by_line = TRUE
    """

    with db.get_cursor() as cursor:
        cursor.execute(sql, [line_id])

def count_active_traps_for_operator(user_id):
    """
    Count active traps on lines assigned to the operator.
    """
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT COUNT(DISTINCT t.trap_id) AS cnt
            FROM Traps t
            JOIN Operator_Line ol
                ON t.line_id = ol.line_id
            WHERE ol.user_id = %s
              AND t.active = TRUE
        """, [user_id])
        row = cursor.fetchone()
        return row["cnt"] if row else 0
