from traptrack.db import get_cursor
import traceback

def get_observation_types():
    """Get all observation types including inactive (for filter dropdowns)."""
    with get_cursor() as cur:
        cur.execute(
            "SELECT observation_id, observation_name, active FROM Observation_Type ORDER BY observation_id"
        )
        return cur.fetchall()


def get_active_observation_types():
    """Get active observation types only (for add forms)."""
    with get_cursor() as cur:
        cur.execute(
            "SELECT observation_id, observation_name, active FROM Observation_Type WHERE active = TRUE ORDER BY observation_id"
        )
        return cur.fetchall()


def get_observation_types_for_edit(current_observation_id):
    """Get active observation types plus the current record's type (even if retired), for edit forms."""
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT observation_id, observation_name, active FROM Observation_Type
            WHERE active = TRUE OR observation_id = %s
            ORDER BY observation_id
            """,
            (current_observation_id,),
        )
        return cur.fetchall()


def get_all_species():
    """Get active species only (for add forms)."""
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


def get_all_operators():
    """Get all operators for filter dropdown."""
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


def get_lines_for_operator(operator_id):
    """Get all active lines for the given operator."""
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


def create_sighting(
    operator_id,
    date_observed,
    observation_id,
    line_id,
    species_id,
    count,
    latitude,
    longitude,
    notes,
):
    """Create a new sighting record."""
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO Incidental_Sightings
                (date_observed, operator_id, observation_id, species_id, line_id, latitude, longitude, count, notes, active)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE)
            RETURNING sighting_id
            """,
            (
                date_observed,
                operator_id,
                observation_id,
                species_id,
                line_id,
                latitude or None,
                longitude or None,
                count,
                notes,
            ),
        )
        return cur.fetchone()["sighting_id"]


def list_sightings(
    operator_id=None,
    line_id=None,
    observation_id=None,
    date_from=None,
    date_to=None,
    page=1,
    per_page=20,
):
    """List sightings with optional filters and pagination."""
    offset = (page - 1) * per_page
    filters = ["s.active = TRUE"]
    params = []

    if operator_id:
        filters.append("s.operator_id = %s")
        params.append(operator_id)
    if line_id:
        filters.append("s.line_id = %s")
        params.append(line_id)
    if observation_id:
        filters.append("s.observation_id = %s")
        params.append(observation_id)
    if date_from:
        filters.append("s.date_observed >= %s")
        params.append(date_from)
    if date_to:
        filters.append("s.date_observed <= %s")
        params.append(date_to + " 23:59:59")

    where = " AND ".join(filters)

    with get_cursor() as cur:
        cur.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM Incidental_Sightings s
            WHERE {where}
            """,
            params,
        )
        total = cur.fetchone()["total"]

        cur.execute(
            f"""
            SELECT
                s.sighting_id,
                s.date_observed,
                s.count,
                s.notes,
                s.latitude,
                s.longitude,
                s.operator_id,
                ot.observation_name,
                sp.species_name,
                l.line_name,
                l.active AS line_active,
                u.first_name || ' ' || u.last_name AS operator_name
            FROM Incidental_Sightings s
            JOIN Observation_Type ot ON s.observation_id = ot.observation_id
            LEFT JOIN Species sp ON s.species_id = sp.species_id
            LEFT JOIN Lines l ON s.line_id = l.line_id
            LEFT JOIN Users u ON s.operator_id = u.user_id
            WHERE {where}
            ORDER BY s.date_observed DESC, s.sighting_id DESC
            LIMIT %s OFFSET %s
            """,
            params + [per_page, offset],
        )
        rows = cur.fetchall()

    total_pages = max(1, (total + per_page - 1) // per_page)
    return {
        "rows": rows,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


def update_sighting(
    sighting_id,
    date_observed,
    observation_id,
    line_id,
    species_id,
    count,
    notes,
    updated_by,
):
    """Update an existing sighting record."""
    with get_cursor() as cur:
        cur.execute(
            """
            UPDATE Incidental_Sightings
            SET date_observed = %s,
                observation_id = %s,
                species_id = %s,
                line_id = %s,
                count = %s,
                notes = %s,
                updated_by = %s,
                updated_at = NOW()
            WHERE sighting_id = %s AND active = TRUE
            """,
            (
                date_observed,
                observation_id,
                species_id,
                line_id,
                count,
                notes,
                updated_by,
                sighting_id,
            ),
        )


def get_line_active_status(line_id):
    """Return active status for a line, or None if not found."""
    with get_cursor() as cur:
        cur.execute("SELECT active FROM Lines WHERE line_id = %s", (line_id,))
        row = cur.fetchone()
        return row["active"] if row else None


def get_sighting_by_id(sighting_id):
    """Get a single sighting record with all related details."""
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT
                s.sighting_id,
                s.date_observed,
                s.count,
                s.notes,
                s.latitude,
                s.longitude,
                s.operator_id,
                s.observation_id,
                s.species_id,
                s.line_id,
                ot.observation_name,
                sp.species_name,
                l.line_name,
                l.active AS line_active,
                u.first_name || ' ' || u.last_name AS operator_name,
                s.updated_at,
                uu.first_name || ' ' || uu.last_name AS updated_by_name
            FROM Incidental_Sightings s
            JOIN Observation_Type ot ON s.observation_id = ot.observation_id
            LEFT JOIN Species sp ON s.species_id = sp.species_id
            LEFT JOIN Lines l ON s.line_id = l.line_id
            LEFT JOIN Users u ON s.operator_id = u.user_id
            LEFT JOIN Users uu ON s.updated_by = uu.user_id
            WHERE s.sighting_id = %s AND s.active = TRUE
            """,
            (sighting_id,),
        )
        return cur.fetchone()

def get_recent_sighting_activity_by_operator_id(operator_id: int, limit: int = 10):
    """
    Return recent incidental sighting activity for one operator.

    Output fields:
    - action_type
    - activity_date
    - line_reference
    - notes
    """
    try:
        with get_cursor() as cur:
            cur.execute(
                """
                SELECT
                    CASE
                        WHEN s.updated_at IS NOT NULL THEN 'Updated incidental sighting'
                        ELSE 'Added incidental sighting'
                    END AS action_type,
                    COALESCE(s.updated_at, s.date_observed, s.created_at) AS activity_date,
                    ('Line #' || COALESCE(s.line_id::text, 'N/A')) AS line_reference,
                    s.notes
                FROM Incidental_Sightings s
                WHERE s.operator_id = %s
                  AND s.active = TRUE
                ORDER BY COALESCE(s.updated_at, s.date_observed, s.created_at) DESC
                LIMIT %s
                """,
                [operator_id, limit],
            )
            return cur.fetchall() or []
    except Exception as e:
        print("get_recent_sighting_activity_by_operator_id error:", e)
        traceback.print_exc()
        return []