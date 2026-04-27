import csv
import io
import traceback

from traptrack import db


ENTITY_CONFIG = {
    "species": {
        "table": "public.species",
        "id_col": "species_id",
        "name_col": "species_name",
    },
    "catch_status": {
        "table": "public.status",
        "id_col": "status_id",
        "name_col": "status_name",
    },
    "bait_type": {
        "table": "public.bait_type",
        "id_col": "bait_id",
        "name_col": "bait_name",
    },
}


def _ensure_table(entity_key: str):
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        cursor.execute(
            f"""
            ALTER TABLE {config["table"]}
            ADD COLUMN IF NOT EXISTS active BOOLEAN NOT NULL DEFAULT TRUE
            """
        )
        cursor.close()
        if conn:
            conn.commit()
        return True
    except Exception as e:
        print(f"_ensure_table {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return False


def _sync_serial_sequence(entity_key: str):
    """Align a SERIAL sequence with the current max primary key in the table."""
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        cursor.execute(
            "SELECT pg_get_serial_sequence(%s, %s) AS seq_name",
            (config["table"], config["id_col"]),
        )
        row = cursor.fetchone()
        seq_name = row["seq_name"] if row else None
        if not seq_name:
            cursor.close()
            return True

        cursor.execute(
            f"""
            SELECT setval(
                %s,
                COALESCE((SELECT MAX({config["id_col"]}) FROM {config["table"]}), 1),
                true
            )
            """,
            (seq_name,),
        )
        cursor.close()
        if conn:
            conn.commit()
        return True
    except Exception as e:
        print(f"_sync_serial_sequence {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return False


def _list_items(entity_key: str):
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        _ensure_table(entity_key)
        cursor.execute(
            f"""
            SELECT {config["id_col"]}, {config["name_col"]}, active, created_by, created_at
            FROM {config["table"]}
            ORDER BY LOWER({config["name_col"]}) ASC, {config["id_col"]} ASC
            """
        )
        rows = cursor.fetchall() or []
        cursor.close()
        return rows
    except Exception as e:
        print(f"_list_items {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return []


def _list_items_page(entity_key: str, page=1, page_size=10):
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        _ensure_table(entity_key)
        cursor.execute(f"SELECT COUNT(*) AS cnt FROM {config['table']}")
        total_rows = cursor.fetchone()["cnt"] or 0
        total_pages = max(1, (total_rows + page_size - 1) // page_size)
        page = max(1, min(page, total_pages))
        offset = (page - 1) * page_size

        cursor.execute(
            f"""
            SELECT {config["id_col"]}, {config["name_col"]}, active, created_by, created_at
            FROM {config["table"]}
            ORDER BY LOWER({config["name_col"]}) ASC, {config["id_col"]} ASC
            LIMIT %s OFFSET %s
            """,
            (page_size, offset),
        )
        rows = cursor.fetchall() or []
        cursor.close()
        return {"page": page, "total": total_pages, "data": rows}
    except Exception as e:
        print(f"_list_items_page {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return {"page": 1, "total": 1, "data": []}


def _list_active_items(entity_key: str):
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        _ensure_table(entity_key)
        cursor.execute(
            f"""
            SELECT {config["id_col"]}, {config["name_col"]}
            FROM {config["table"]}
            WHERE active = TRUE
            ORDER BY LOWER({config["name_col"]}) ASC, {config["id_col"]} ASC
            """
        )
        rows = cursor.fetchall() or []
        cursor.close()
        return rows
    except Exception as e:
        print(f"_list_active_items {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return []


def _item_exists(entity_key: str, name: str, exclude_id: int | None = None):
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        _ensure_table(entity_key)
        if exclude_id is None:
            cursor.execute(
                f"""
                SELECT 1
                FROM {config["table"]}
                WHERE LOWER({config["name_col"]}) = LOWER(%s)
                LIMIT 1
                """,
                (name,),
            )
        else:
            cursor.execute(
                f"""
                SELECT 1
                FROM {config["table"]}
                WHERE LOWER({config["name_col"]}) = LOWER(%s)
                  AND {config["id_col"]} <> %s
                LIMIT 1
                """,
                (name, exclude_id),
            )
        row = cursor.fetchone()
        cursor.close()
        return row is not None
    except Exception as e:
        print(f"_item_exists {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return False


def _get_item(entity_key: str, item_id: int):
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        _ensure_table(entity_key)
        cursor.execute(
            f"""
            SELECT {config["id_col"]}, {config["name_col"]}, active, created_by, created_at
            FROM {config["table"]}
            WHERE {config["id_col"]} = %s
            """,
            (item_id,),
        )
        row = cursor.fetchone()
        cursor.close()
        return row
    except Exception as e:
        print(f"_get_item {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return None


def _add_item(entity_key: str, name: str, created_by: int | None = None):
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        _ensure_table(entity_key)
        _sync_serial_sequence(entity_key)
        cursor.execute(
            f"""
            INSERT INTO {config["table"]} ({config["name_col"]}, created_by)
            VALUES (%s, %s)
            RETURNING {config["id_col"]}
            """,
            (name, created_by),
        )
        row = cursor.fetchone()
        cursor.close()
        if conn:
            conn.commit()
        return {"success": True, config["id_col"]: row[config["id_col"]]}
    except Exception as e:
        print(f"_add_item {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return {"success": False}


def _update_item(entity_key: str, item_id: int, name: str):
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        _ensure_table(entity_key)
        cursor.execute(
            f"""
            UPDATE {config["table"]}
            SET {config["name_col"]} = %s
            WHERE {config["id_col"]} = %s
            RETURNING {config["id_col"]}
            """,
            (name, item_id),
        )
        row = cursor.fetchone()
        cursor.close()
        if conn:
            conn.commit()
        return True if row else False
    except Exception as e:
        print(f"_update_item {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return False


def _set_active(entity_key: str, item_id: int, active: bool):
    config = ENTITY_CONFIG[entity_key]
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        _ensure_table(entity_key)
        cursor.execute(
            f"""
            UPDATE {config["table"]}
            SET active = %s
            WHERE {config["id_col"]} = %s
              AND active <> %s
            RETURNING {config["id_col"]}
            """,
            (active, item_id, active),
        )
        row = cursor.fetchone()
        cursor.close()
        if conn:
            conn.commit()
        return True if row else False
    except Exception as e:
        print(f"_set_active {entity_key} error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return False


def ensure_species_table():
    return _ensure_table("species")


def list_species():
    return _list_items("species")


def list_species_page(page=1, page_size=10):
    return _list_items_page("species", page=page, page_size=page_size)


def list_active_species():
    """
    Return all active species types that are available for selection lists.

    This helper is intended for other modules that need species options for
    forms, filters, or record creation flows. Retired species are excluded,
    but existing trap catch records can still reference them safely.

    Returns:
        list[dict]: A list of rows containing:
            - species_id
            - species_name
    """
    return _list_active_items("species")


def get_species_by_id(species_id: int):
    return _get_item("species", species_id)


def species_exists(species_name: str, exclude_id: int | None = None):
    return _item_exists("species", species_name, exclude_id)


def add_species(species_name: str, created_by: int | None = None):
    return _add_item("species", species_name, created_by)


def update_species(species_id: int, species_name: str):
    return _update_item("species", species_id, species_name)


def retire_species(species_id: int):
    return _set_active("species", species_id, False)


def activate_species(species_id: int):
    return _set_active("species", species_id, True)


def ensure_catch_status_table():
    return _ensure_table("catch_status")


def list_catch_statuses():
    return _list_items("catch_status")


def list_catch_statuses_page(page=1, page_size=10):
    return _list_items_page("catch_status", page=page, page_size=page_size)


def list_active_catch_statuses():
    """
    Return all active trap catch statuses that are available for selection.

    Use this helper when another module needs the current set of selectable
    catch statuses. Retired statuses are intentionally excluded from the
    returned list.

    Returns:
        list[dict]: A list of rows containing:
            - status_id
            - status_name
    """
    return _list_active_items("catch_status")


def get_catch_status_by_id(status_id: int):
    return _get_item("catch_status", status_id)


def catch_status_exists(status_name: str, exclude_id: int | None = None):
    return _item_exists("catch_status", status_name, exclude_id)


def add_catch_status(status_name: str, created_by: int | None = None):
    return _add_item("catch_status", status_name, created_by)


def update_catch_status(status_id: int, status_name: str):
    return _update_item("catch_status", status_id, status_name)


def retire_catch_status(status_id: int):
    return _set_active("catch_status", status_id, False)


def activate_catch_status(status_id: int):
    return _set_active("catch_status", status_id, True)


def ensure_bait_type_table():
    return _ensure_table("bait_type")


def list_bait_types():
    return _list_items("bait_type")


def list_bait_types_page(page=1, page_size=10):
    return _list_items_page("bait_type", page=page, page_size=page_size)


def list_active_bait_types():
    """
    Return all active bait types that are available for selection lists.

    This helper is designed for reuse by record-entry or filtering modules
    that should only show bait types that are currently active.

    Returns:
        list[dict]: A list of rows containing:
            - bait_id
            - bait_name
    """
    return _list_active_items("bait_type")


def get_bait_type_by_id(bait_id: int):
    return _get_item("bait_type", bait_id)


def bait_type_exists(bait_name: str, exclude_id: int | None = None):
    return _item_exists("bait_type", bait_name, exclude_id)


def add_bait_type(bait_name: str, created_by: int | None = None):
    return _add_item("bait_type", bait_name, created_by)


def update_bait_type(bait_id: int, bait_name: str):
    return _update_item("bait_type", bait_id, bait_name)


def retire_bait_type(bait_id: int):
    return _set_active("bait_type", bait_id, False)


def activate_bait_type(bait_id: int):
    return _set_active("bait_type", bait_id, True)


CSV_HEADERS = [
    "Code (Trap ID)",
    "Date",
    "Recorded By",
    "Species Caught",
    "Sex",
    "Maturity",
    "Status",
    "Rebaited",
    "Bait Type",
    "Trap Condition",
    "Strikes",
    "Notes",
]


def _write_trap_catch_csv_rows(writer, records):
    writer.writerow(CSV_HEADERS)

    for row in records:
        date_checked = row.get("date_checked")
        if date_checked:
            date_checked = date_checked.strftime("%d/%m/%Y %H:%M")

        writer.writerow(
            [
                row.get("trap_code") or "",
                date_checked or "",
                row.get("recorded_by") or "",
                row.get("species_caught") or "",
                row.get("sex") or "",
                row.get("maturity") or "",
                row.get("status") or "",
                "Yes" if row.get("rebaited") else "No",
                row.get("bait_type") or "",
                row.get("trap_condition") or "",
                row.get("strikes") if row.get("strikes") is not None else "",
                row.get("notes") or "",
            ]
        )


def get_line_name(line_id: int):
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        cursor.execute(
            """
            SELECT line_name
            FROM Lines
            WHERE line_id = %s
            LIMIT 1
            """,
            (line_id,),
        )
        row = cursor.fetchone()
        cursor.close()
        return row["line_name"] if row else None
    except Exception as e:
        print("get_line_name error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return None


def list_trap_catch_records_by_line(line_id: int):
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        cursor.execute(
            """
            SELECT
                t.trap_code AS trap_code,
                tc.date_checked,
                CONCAT(u.first_name, ' ', u.last_name) AS recorded_by,
                s.species_name AS species_caught,
                tc.sex,
                tc.maturity,
                st.status_name AS status,
                tc.rebaited,
                bt.bait_name AS bait_type,
                cond.condition_name AS trap_condition,
                tc.strikes,
                tc.notes
            FROM Trap_Catches tc
            JOIN Traps t ON tc.trap_id = t.trap_id
            JOIN Users u ON tc.operator_id = u.user_id
            JOIN Species s ON tc.species_id = s.species_id
            JOIN Status st ON tc.status_id = st.status_id
            JOIN Bait_Type bt ON tc.bait_id = bt.bait_id
            JOIN Trap_Condition cond ON tc.condition_id = cond.condition_id
            WHERE t.line_id = %s
            ORDER BY tc.date_checked DESC, tc.catch_id DESC
            """,
            (line_id,),
        )
        rows = cursor.fetchall() or []
        cursor.close()
        return rows
    except Exception as e:
        print("list_trap_catch_records_by_line error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return []


def list_trap_catch_records_by_ids(catch_ids):
    if not catch_ids:
        return []

    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        placeholders = ", ".join(["%s"] * len(catch_ids))
        cursor.execute(
            f"""
            SELECT
                tc.catch_id,
                t.trap_code AS trap_code,
                tc.date_checked,
                CONCAT(u.first_name, ' ', u.last_name) AS recorded_by,
                s.species_name AS species_caught,
                tc.sex,
                tc.maturity,
                st.status_name AS status,
                tc.rebaited,
                bt.bait_name AS bait_type,
                cond.condition_name AS trap_condition,
                tc.strikes,
                tc.notes
            FROM Trap_Catches tc
            JOIN Traps t ON tc.trap_id = t.trap_id
            JOIN Users u ON tc.operator_id = u.user_id
            JOIN Species s ON tc.species_id = s.species_id
            JOIN Status st ON tc.status_id = st.status_id
            JOIN Bait_Type bt ON tc.bait_id = bt.bait_id
            JOIN Trap_Condition cond ON tc.condition_id = cond.condition_id
            WHERE tc.catch_id IN ({placeholders})
            ORDER BY tc.date_checked DESC, tc.catch_id DESC
            """,
            tuple(catch_ids),
        )
        rows = cursor.fetchall() or []
        cursor.close()
        return rows
    except Exception as e:
        print("list_trap_catch_records_by_ids error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return []


def list_trap_catch_records_by_filters(
    line_id=None,
    trap_code=None,
    species_id=None,
    status_id=None,
    operator_id=None,
    date_from=None,
    date_to=None,
):
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        sql = """
            SELECT
                tc.catch_id,
                t.trap_code AS trap_code,
                tc.date_checked,
                CONCAT(u.first_name, ' ', u.last_name) AS recorded_by,
                s.species_name AS species_caught,
                tc.sex,
                tc.maturity,
                st.status_name AS status,
                tc.rebaited,
                bt.bait_name AS bait_type,
                cond.condition_name AS trap_condition,
                tc.strikes,
                tc.notes
            FROM Trap_Catches tc
            JOIN Traps t ON tc.trap_id = t.trap_id
            JOIN Users u ON tc.operator_id = u.user_id
            JOIN Species s ON tc.species_id = s.species_id
            JOIN Status st ON tc.status_id = st.status_id
            JOIN Bait_Type bt ON tc.bait_id = bt.bait_id
            JOIN Trap_Condition cond ON tc.condition_id = cond.condition_id
            WHERE 1=1
        """
        params = []

        if line_id:
            sql += " AND t.line_id = %s"
            params.append(line_id)
        if trap_code:
            sql += " AND t.trap_code ILIKE %s"
            params.append(f"%{trap_code}%")
        if species_id:
            sql += " AND tc.species_id = %s"
            params.append(species_id)
        if status_id:
            sql += " AND tc.status_id = %s"
            params.append(status_id)
        if operator_id:
            sql += " AND tc.operator_id = %s"
            params.append(operator_id)
        if date_from:
            sql += " AND tc.date_checked >= %s"
            params.append(date_from)
        if date_to:
            sql += " AND tc.date_checked <= %s"
            params.append(date_to)

        sql += " ORDER BY tc.date_checked DESC, tc.catch_id DESC"
        cursor.execute(sql, tuple(params))
        rows = cursor.fetchall() or []
        cursor.close()
        return rows
    except Exception as e:
        print("list_trap_catch_records_by_filters error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return []


def build_trap_catch_csv_text(line_id: int):
    records = list_trap_catch_records_by_line(line_id)
    output = io.StringIO()
    writer = csv.writer(output)
    _write_trap_catch_csv_rows(writer, records)

    csv_text = output.getvalue()
    output.close()
    return csv_text


def build_trap_catch_csv_text_by_ids(catch_ids):
    records = list_trap_catch_records_by_ids(catch_ids)
    output = io.StringIO()
    writer = csv.writer(output)
    _write_trap_catch_csv_rows(writer, records)

    csv_text = output.getvalue()
    output.close()
    return csv_text


def build_trap_catch_csv_text_by_filters(
    line_id=None,
    trap_code=None,
    species_id=None,
    status_id=None,
    operator_id=None,
    date_from=None,
    date_to=None,
):
    records = list_trap_catch_records_by_filters(
        line_id=line_id,
        trap_code=trap_code,
        species_id=species_id,
        status_id=status_id,
        operator_id=operator_id,
        date_from=date_from,
        date_to=date_to,
    )
    output = io.StringIO()
    writer = csv.writer(output)
    _write_trap_catch_csv_rows(writer, records)

    csv_text = output.getvalue()
    output.close()
    return csv_text
