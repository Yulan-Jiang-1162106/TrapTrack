import json
from traptrack import db
from traptrack.dao import trap_dao


# add for observer (no used)
def get_all_lines():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                line_id,
                line_name,
                line_type,
                description,
                active
            FROM Lines
            ORDER BY line_id DESC
        """)
        return cursor.fetchall()
    

# def list_lines():
#     with db.get_cursor() as cursor:
#         cursor.execute("""
#             SELECT
#                 l.line_id,
#                 l.line_name,
#                 l.line_type,
#                 l.description,
#                 l.active,
#                 l.created_at,
#                 u.username AS created_by_name
#             FROM Lines l
#             LEFT JOIN Users u
#                 ON l.created_by = u.user_id
#             ORDER BY l.line_name
#         """)
#         return cursor.fetchall()

# (no used)
def list_lines():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                l.line_id,
                l.line_name,
                l.description,
                l.active,
                l.created_at,
                l.center_latitude,
                l.center_longitude,
                u.username AS created_by_name,
                STRING_AGG(
                    TRIM(COALESCE(op.first_name, '') || ' ' || COALESCE(op.last_name, '')),
                    ', '
                    ORDER BY op.first_name, op.last_name, op.username
                ) FILTER (WHERE op.user_id IS NOT NULL) AS operator_names
            FROM Lines l
            LEFT JOIN Users u
                ON l.created_by = u.user_id
            LEFT JOIN Operator_Line ol
                ON l.line_id = ol.line_id
            LEFT JOIN Users op
                ON ol.user_id = op.user_id
               AND op.role = 'Operator'
            GROUP BY
                l.line_id,
                l.line_name,
                l.description,
                l.active,
                l.created_at,
                l.center_latitude,
                l.center_longitude,
                u.username
            ORDER BY line_id DESC
        """)
        return cursor.fetchall()
    
    
# only query one line
def get_line(line_id):
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                l.line_id,
                l.line_name,
                l.line_type,
                l.description,
                l.active,
                l.created_at,
                l.boundary_geojson,
                l.track_geojson,
                l.center_latitude,
                l.center_longitude,
                u.username AS created_by_name
            FROM Lines l
            LEFT JOIN Users u
                ON l.created_by = u.user_id
            WHERE l.line_id = %s
        """, (line_id,))
        return cursor.fetchone()
    
 #When editing: Check 'Are there any lines with the same name besides myself'
def get_other_line_by_name(line_name, line_id):
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                line_id,
                line_name
            FROM Lines
            WHERE LOWER(line_name) = LOWER(%s)
              AND line_id <> %s
            LIMIT 1
        """, (line_name, line_id))
        return cursor.fetchone()

# when you add a line check whether the name is duplicated
def get_line_by_name(line_name):
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                line_id,
                line_name
            FROM Lines
            WHERE LOWER(line_name) = LOWER(%s)
            LIMIT 1
        """, (line_name,))
        return cursor.fetchone()

def create_line(line_name, line_type, description,
                boundary_geojson=None, track_geojson=None,
                center_latitude=None, center_longitude=None,
                created_by=None):

    with db.get_cursor() as cursor:
        cursor.execute("""
            INSERT INTO Lines
            (
                line_name,
                line_type,
                description,
                active,
                boundary_geojson,
                track_geojson,
                center_latitude,
                center_longitude,
                created_by
            )
            VALUES (%s,%s,%s,TRUE,%s,%s,%s,%s,%s)
            RETURNING line_id
        """, (
            line_name,
            line_type,
            description,
            json.dumps(boundary_geojson) if boundary_geojson else None,
            json.dumps(track_geojson) if track_geojson else None,
            center_latitude,
            center_longitude,
            created_by
        ))

def update_line_geometry(line_id, boundary_geojson, track_geojson,
                         center_latitude=None, center_longitude=None):
    with db.get_cursor() as cursor:
        cursor.execute("""
            UPDATE Lines
            SET
                boundary_geojson = %s,
                track_geojson = %s,
                center_latitude = %s,
                center_longitude = %s
            WHERE line_id = %s
        """, (
            json.dumps(boundary_geojson) if boundary_geojson else None,
            json.dumps(track_geojson) if track_geojson else None,
            center_latitude,
            center_longitude,
            line_id
        ))

# when edit line, save changes 
def update_line(line_id, line_name, description,
        boundary_geojson=None, track_geojson=None,
        center_latitude=None, center_longitude=None):
    with db.get_cursor() as cursor:
        cursor.execute("""
            UPDATE Lines
            SET
                line_name = %s,
                description = %s,
                boundary_geojson = %s,
                track_geojson = %s,
                center_latitude = %s,
                center_longitude = %s
            WHERE line_id = %s
        """, (
            line_name,
            description,
            json.dumps(boundary_geojson) if boundary_geojson else None,
            json.dumps(track_geojson) if track_geojson else None,
            center_latitude,
            center_longitude,
            line_id
        ))

# when retired or activated a line 
def update_line_active(line_id, active):
    with db.get_cursor() as cursor:
        cursor.execute("""
            UPDATE Lines
            SET active = %s
            WHERE line_id = %s
        """, (active, line_id))

    # link to trap
    if active:
        # line restore again→ activate trap
        trap_dao.reactivate_traps_by_line_id(line_id)
    else:
        # line retire → retire trap
        trap_dao.retire_traps_by_line_id(line_id)


def list_operators_for_line(line_id):
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                u.user_id,
                u.username,
                u.first_name,
                u.last_name,
                u.email
            FROM Operator_Line ol
            JOIN Users u
                ON ol.user_id = u.user_id
            WHERE ol.line_id = %s
                AND u.role = 'Operator'
            ORDER BY u.first_name, u.last_name, u.username
        """, (line_id,))
        return cursor.fetchall()

def assign_operator_to_line(user_id, line_id):
    with db.get_cursor() as cursor:
        cursor.execute("""
            INSERT INTO Operator_Line (user_id, line_id)
            VALUES (%s, %s)
            ON CONFLICT (user_id, line_id) DO NOTHING
        """, (user_id, line_id))

# admin line detail display name
def list_all_operators():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                user_id,
                username,
                first_name,
                last_name,
                email
            FROM Users
            WHERE role = 'Operator'
              AND active = TRUE
            ORDER BY first_name, last_name, username
        """)
        return cursor.fetchall()
    




# remove operator for admin on line detail website 
def remove_operator_from_line(user_id, line_id):
    with db.get_cursor() as cursor:
        cursor.execute("""
            DELETE FROM Operator_Line
            WHERE user_id = %s
              AND line_id = %s
        """, (user_id, line_id))



# Add permission to view lines for admin and operator
def list_line_assignments_for_admin():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                l.line_id,
                l.line_name,
                l.description,
                l.active,
                STRING_AGG(
                    CASE
                        WHEN COALESCE(u.first_name, '') <> '' OR COALESCE(u.last_name, '') <> ''
                        THEN TRIM(COALESCE(u.first_name, '') || ' ' || COALESCE(u.last_name, ''))
                        ELSE u.username
                    END,
                    ', '
                    ORDER BY u.first_name, u.last_name, u.username
                ) FILTER (WHERE u.user_id IS NOT NULL) AS operator_names
            FROM Lines l
            LEFT JOIN Operator_Line ol
                ON l.line_id = ol.line_id
            LEFT JOIN Users u
                ON ol.user_id = u.user_id
               AND u.role = 'Operator'
            GROUP BY
                l.line_id,
                l.line_name,
                l.description,
                l.active
            ORDER BY line_id DESC
        """)
        return cursor.fetchall()

# for operator list their own line first and other lines
def list_line_assignments_for_operator(user_id):
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                l.line_id,
                l.line_name,
                l.description,
                l.active,
                STRING_AGG(
                    CASE
                        WHEN COALESCE(u.first_name, '') <> '' OR COALESCE(u.last_name, '') <> ''
                        THEN TRIM(COALESCE(u.first_name, '') || ' ' || COALESCE(u.last_name, ''))
                        ELSE u.username
                    END,
                    ', '
                    ORDER BY u.first_name, u.last_name, u.username
                ) FILTER (WHERE u.user_id IS NOT NULL) AS operator_names
            FROM Lines l
            JOIN Operator_Line myol
                ON l.line_id = myol.line_id
               AND myol.user_id = %s
            LEFT JOIN Operator_Line ol
                ON l.line_id = ol.line_id
            LEFT JOIN Users u
                ON ol.user_id = u.user_id
               AND u.role = 'Operator'
            GROUP BY
                l.line_id,
                l.line_name,
                l.description,
                l.active
            ORDER BY line_id DESC
        """, (user_id,))
        return cursor.fetchall()
#operator see lines
# def list_lines_for_operator(user_id):

#     sql = """
#         SELECT l.line_id,
#                l.line_name,
#                l.line_type,
#                l.description,
#                l.active,
#                l.created_at
#         FROM Lines l
#         JOIN Line_Operators lo
#             ON l.line_id = lo.line_id
#         WHERE lo.user_id = %s
#         AND l.active = TRUE
#         ORDER BY line_id DESC
#     """

#     with db.get_cursor() as cursor:
#         cursor.execute(sql,[user_id])
#         return cursor.fetchall()

#operator see lines(include retired line)
def list_lines_for_operator(user_id, status=None):
    sql = """
        SELECT
            l.line_id,
            l.line_name,
            l.line_type,
            l.description,
            l.active,
            l.created_at,
            u.username AS created_by_name,
            STRING_AGG(
                TRIM(COALESCE(op.first_name, '') || ' ' || COALESCE(op.last_name, '')),
                ', '
                ORDER BY op.first_name, op.last_name, op.username
            ) FILTER (WHERE op.user_id IS NOT NULL) AS operator_names,

            CASE
                WHEN EXISTS (
                    SELECT 1
                    FROM Operator_Line myol
                    WHERE myol.line_id = l.line_id
                      AND myol.user_id = %s
                )
                THEN TRUE
                ELSE FALSE
            END AS is_mine,

            CASE
                WHEN EXISTS (
                    SELECT 1
                    FROM Operator_Line myol
                    WHERE myol.line_id = l.line_id
                      AND myol.user_id = %s
                )
                THEN 0
                ELSE 1
            END AS sort_mine

        FROM Lines l
        LEFT JOIN Users u
            ON l.created_by = u.user_id
        LEFT JOIN Operator_Line ol
            ON l.line_id = ol.line_id
        LEFT JOIN Users op
            ON ol.user_id = op.user_id
           AND op.role = 'Operator'
    """

    where = []
    params = [user_id, user_id]

    if status == "active":
        where.append("l.active = TRUE")
    elif status == "inactive":
        where.append("l.active = FALSE")

    if where:
        sql += " WHERE " + " AND ".join(where)

    sql += """
        GROUP BY
            l.line_id,
            l.line_name,
            l.line_type,
            l.description,
            l.active,
            l.created_at,
            u.username
        ORDER BY
            sort_mine ASC,
            l.line_id DESC
    """

    with db.get_cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()



# def list_lines_for_operator(user_id):
#     sql = """
#         SELECT DISTINCT
#             l.line_id,
#             l.line_name,
#             l.line_type,
#             l.description,
#             l.active,
#             l.created_at
#         FROM Lines l
#         JOIN Operator_Line lo
#             ON l.line_id = lo.line_id
#         WHERE lo.user_id = %s
#         ORDER BY line_id DESC
#     """
#     with db.get_cursor() as cursor:
#         cursor.execute(sql, [user_id])
#         return cursor.fetchall()
    
    
    
#observer see a line detail
def get_line_by_id(line_id):   
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                l.line_id,
                l.line_name,
                l.line_type,
                l.description,
                l.active,
                l.created_at,
                l.created_by,
                l.boundary_geojson,
                l.track_geojson,
                l.center_latitude,
                l.center_longitude,
                (u.first_name || ' ' || u.last_name) AS created_by_name,
                COALESCE(
                    STRING_AGG(
                        DISTINCT (op.first_name || ' ' || op.last_name),
                        ', '
                    ),
                    ''
                ) AS operator_names
            FROM Lines l
            LEFT JOIN Users u
                ON l.created_by = u.user_id
            LEFT JOIN Operator_Line ol
                ON l.line_id = ol.line_id
            LEFT JOIN Users op
                ON ol.user_id = op.user_id
            WHERE l.line_id = %s
            GROUP BY
                l.line_id,
                l.line_name,
                l.line_type,
                l.description,
                l.active,
                l.created_at,
                l.created_by,
                l.boundary_geojson,
                l.track_geojson,
                l.center_latitude,
                l.center_longitude,
                u.first_name,
                u.last_name
        """, (line_id,))
        return cursor.fetchone()

# def get_traps_by_line_id(line_id):
#     with db.get_cursor() as cursor:
#         cursor.execute("""
#             SELECT
#                 t.trap_id,
#                 t.trap_code,
#                 t.latitude,
#                 t.longitude,
#                 t.active,
#                 tt.trap_name AS trap_type
#             FROM Traps t
#             LEFT JOIN Trap_Type tt
#                 ON t.trap_type_id = tt.trap_type_id
#             WHERE t.line_id = %s
#             AND t.active = TRUE   
#             ORDER BY t.trap_code
#         """, (line_id,))
#         return cursor.fetchall()
    

# def get_traps_by_line_id(line_id, include_inactive=False):
#     sql = """
#         SELECT
#             t.trap_id,
#             t.trap_code,
#             t.line_id,
#             l.line_name,
#             t.created_by,
#             CONCAT_WS(' ', u.first_name, u.last_name) AS created_by_name,
#             t.created_at,
#             t.latitude,
#             t.longitude,
#             t.active,
#             tt.trap_name AS trap_type
#         FROM Traps t
#         LEFT JOIN Trap_Type tt
#             ON t.trap_type_id = tt.trap_type_id
#         LEFT JOIN Lines l
#             ON t.line_id = l.line_id
#         LEFT JOIN Users u
#             ON t.created_by = u.user_id
#         WHERE t.line_id = %s
#     """
#     params = [line_id]

#     if not include_inactive:
#         sql += " AND t.active = TRUE"

#     sql += " ORDER BY t.trap_code"

#     with db.get_cursor() as cursor:
#         cursor.execute(sql, params)
#         return cursor.fetchall()
    
#observer only see active list lines
def list_active_lines_for_observer(
        line_name=None,
        operator_id=None,
        created_by_id=None):

    sql = """
        SELECT
            l.line_id,
            l.line_name,
            l.description,
            l.created_at,
            CONCAT_WS(' ', u.first_name, u.last_name) AS created_by_name,
            COALESCE(ops.operator_names, '') AS operator_names
        FROM Lines l

        LEFT JOIN Users u
            ON l.created_by = u.user_id

        LEFT JOIN (
            SELECT
                ol.line_id,
                STRING_AGG(
                    CONCAT_WS(' ', u2.first_name, u2.last_name),
                    ', ' ORDER BY u2.first_name
                ) AS operator_names
            FROM Operator_Line ol
            JOIN Users u2
                ON ol.user_id = u2.user_id
            GROUP BY ol.line_id
        ) ops
            ON l.line_id = ops.line_id

        WHERE l.active = TRUE
    """

    params = []

    if line_name:
        sql += " AND l.line_name = %s"
        params.append(line_name)

    if created_by_id:
        sql += " AND l.created_by = %s"
        params.append(created_by_id)

    if operator_id:
        sql += """
            AND EXISTS (
                SELECT 1
                FROM Operator_Line ol2
                WHERE ol2.line_id = l.line_id
                AND ol2.user_id = %s
            )
        """
        params.append(operator_id)

    sql += " ORDER BY l.line_id DESC"

    with db.get_cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()

# add search popup on admin line list
def list_lines_page(line_name=None,
                    operator=None,
                    created_by=None,
                    line_name_select=None,
                    operator_select=None,
                    created_by_select=None,
                    active=None,
                    page=1,
                    page_size=10):

    where = []
    params = []

    # save old fuzzy search
    if line_name:
        where.append("l.line_name ILIKE %s")
        params.append(f"%{line_name}%")

    if created_by:
        where.append("""
            CONCAT_WS(' ', creator.first_name, creator.last_name) ILIKE %s
        """)
        params.append(f"%{created_by}%")

    if operator:
        where.append("""
            EXISTS (
                SELECT 1
                FROM Operator_Line lo2
                JOIN Users op2
                    ON lo2.user_id = op2.user_id
                WHERE lo2.line_id = l.line_id
                  AND CONCAT_WS(' ', op2.first_name, op2.last_name) ILIKE %s
            )
        """)
        params.append(f"%{operator}%")

    # add dropdown precision search
    if line_name_select:
        where.append("l.line_name = %s")
        params.append(line_name_select)

    if created_by_select:
        where.append("l.created_by = %s")
        params.append(int(created_by_select))

    if operator_select:
        where.append("""
            EXISTS (
                SELECT 1
                FROM Operator_Line lo3
                WHERE lo3.line_id = l.line_id
                  AND lo3.user_id = %s
            )
        """)
        params.append(int(operator_select))

    if active is not None:
        where.append("l.active = %s")
        params.append(active)

    where_sql = ""
    if where:
        where_sql = "WHERE " + " AND ".join(where)

    count_sql = f"""
        SELECT COUNT(*) AS total_rows
        FROM Lines l
        LEFT JOIN Users creator
            ON l.created_by = creator.user_id
        {where_sql}
    """

    data_sql = f"""
        SELECT
            l.line_id,
            l.line_name,
            l.line_type,
            l.description,
            l.active,
            l.created_at,

            CONCAT_WS(' ', creator.first_name, creator.last_name)
                AS created_by_name,

            COALESCE(
                (
                    SELECT STRING_AGG(
                        CASE
                            WHEN COALESCE(op.first_name, '') <> '' OR COALESCE(op.last_name, '') <> ''
                            THEN CONCAT_WS(' ', op.first_name, op.last_name)
                            ELSE op.username
                        END,
                        ', '
                        ORDER BY op.first_name, op.last_name, op.username
                    )
                    FROM Operator_Line lo
                    JOIN Users op
                        ON lo.user_id = op.user_id
                    WHERE lo.line_id = l.line_id
                      AND op.role = 'Operator'
                ),
                ''
            ) AS operator_names,

            COALESCE(
                (
                    SELECT COUNT(*)
                    FROM Traps t
                    WHERE t.line_id = l.line_id
                ),
                0
            ) AS trap_count

        FROM Lines l
        LEFT JOIN Users creator
            ON l.created_by = creator.user_id

        {where_sql}

        ORDER BY l.line_id DESC
        LIMIT %s OFFSET %s
    """

    with db.get_cursor() as cursor:
        cursor.execute(count_sql, params)
        total_rows = cursor.fetchone()["total_rows"] or 0

        total_pages = (total_rows + page_size - 1) // page_size
        if total_pages == 0:
            total_pages = 1

        offset = (page - 1) * page_size

        cursor.execute(data_sql, params + [page_size, offset])
        data = cursor.fetchall()

    return {
        "data": data,
        "page": page,
        "total": total_pages
    }
    
    

    
    #add three function to search on operator lines website  
def list_line_name_options():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT
                line_id,
                line_name
            FROM Lines
            ORDER BY line_id DESC
        """)
        return cursor.fetchall()


def list_operator_options():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT DISTINCT
                u.user_id,
                CASE
                    WHEN COALESCE(u.first_name, '') <> '' OR COALESCE(u.last_name, '') <> ''
                    THEN CONCAT_WS(' ', u.first_name, u.last_name)
                    ELSE u.username
                END AS full_name
            FROM Users u
            JOIN Operator_Line ol
                ON u.user_id = ol.user_id
            WHERE u.role = 'Operator'
            ORDER BY full_name
        """)
        return cursor.fetchall()


def list_creator_options():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT DISTINCT
                u.user_id,
                CASE
                    WHEN COALESCE(u.first_name, '') <> '' OR COALESCE(u.last_name, '') <> ''
                    THEN CONCAT_WS(' ', u.first_name, u.last_name)
                    ELSE u.username
                END AS full_name
            FROM Users u
            JOIN Lines l
                ON l.created_by = u.user_id
            ORDER BY full_name
        """)
        return cursor.fetchall()
    
    
    
    
      #add  three functions to search on observer lines website  
    
def list_line_name_options_for_observer():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT DISTINCT
                l.line_name
            FROM Lines l
            WHERE l.active = TRUE
            ORDER BY l.line_name
        """)
        return cursor.fetchall()
    
def list_operator_options_for_observer():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT DISTINCT
                u.user_id,
                CASE
                    WHEN COALESCE(u.first_name, '') <> '' OR COALESCE(u.last_name, '') <> ''
                    THEN CONCAT_WS(' ', u.first_name, u.last_name)
                    ELSE u.username
                END AS full_name
            FROM Users u
            JOIN Operator_Line ol
                ON u.user_id = ol.user_id
            JOIN Lines l
                ON ol.line_id = l.line_id
            WHERE u.role = 'Operator'
              AND l.active = TRUE
            ORDER BY full_name
        """)
        return cursor.fetchall()
    
def list_creator_options_for_observer():
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT DISTINCT
                u.user_id,
                CASE
                    WHEN COALESCE(u.first_name, '') <> '' OR COALESCE(u.last_name, '') <> ''
                    THEN CONCAT_WS(' ', u.first_name, u.last_name)
                    ELSE u.username
                END AS full_name
            FROM Users u
            JOIN Lines l
                ON l.created_by = u.user_id
            WHERE l.active = TRUE
            ORDER BY full_name
        """)
        return cursor.fetchall()
    
    
def list_lines_for_observer(
        line_name=None,
        operator_id=None,
        created_by_id=None,
        status=None):

    sql = """
        SELECT
            l.line_id,
            l.line_name,
            l.description,
            l.active,
            l.created_at,
            CONCAT_WS(' ', u.first_name, u.last_name) AS created_by_name,
            COALESCE(ops.operator_names, '') AS operator_names
        FROM Lines l

        LEFT JOIN Users u
            ON l.created_by = u.user_id

        LEFT JOIN (
            SELECT
                ol.line_id,
                STRING_AGG(
                    CONCAT_WS(' ', u2.first_name, u2.last_name),
                    ', ' ORDER BY u2.first_name
                ) AS operator_names
            FROM Operator_Line ol
            JOIN Users u2
                ON ol.user_id = u2.user_id
            GROUP BY ol.line_id
        ) ops
            ON l.line_id = ops.line_id
    """

    where = []
    params = []

    if line_name:
        where.append("l.line_name = %s")
        params.append(line_name)

    if created_by_id:
        where.append("l.created_by = %s")
        params.append(created_by_id)

    if operator_id:
        where.append("""
            EXISTS (
                SELECT 1
                FROM Operator_Line ol2
                WHERE ol2.line_id = l.line_id
                  AND ol2.user_id = %s
            )
        """)
        params.append(operator_id)

    if status == "active":
        where.append("l.active = TRUE")
    elif status == "inactive":
        where.append("l.active = FALSE")

    if where:
        sql += " WHERE " + " AND ".join(where)

    sql += " ORDER BY l.line_id DESC"

    with db.get_cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()