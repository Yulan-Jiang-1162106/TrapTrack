import traceback

from flask_bcrypt import Bcrypt

from traptrack import db

bcrypt = Bcrypt()

"""
This module contains all database operations related to users, including:
- authentication
- profile updates
- admin user management
"""


def get_user_by_username(username: str):
    cur = db.get_cursor()
    try:
        cur.execute(
            """
            SELECT
                user_id,
                username,
                email,
                password_hash,
                role,
                first_name,
                last_name,
                phone,
                emergency_contact,
                active,
                created_at
            FROM public.users
            WHERE username = %s
            LIMIT 1;
            """,
            (username,),
        )
        row = cur.fetchone()
        cur.close()
        return row
    except Exception:
        traceback.print_exc()
        return None


def get_user_by_email(email: str):
    cur = db.get_cursor()
    try:
        cur.execute(
            """
            SELECT
                user_id,
                username,
                email,
                password_hash,
                role,
                first_name,
                last_name,
                phone,
                emergency_contact,
                active,
                created_at
            FROM public.users
            WHERE email = %s
            LIMIT 1;
            """,
            (email.lower(),),
        )
        row = cur.fetchone()
        cur.close()
        return row
    except Exception:
        traceback.print_exc()
        return None


def get_user_by_id(user_id: int):
    cur = db.get_cursor()
    try:
        cur.execute(
            """
            SELECT
                user_id,
                username,
                email,
                password_hash,
                role,
                first_name,
                last_name,
                phone,
                emergency_contact,
                active,
                created_at
            FROM public.users
            WHERE user_id = %s
            LIMIT 1;
            """,
            (user_id,),
        )
        row = cur.fetchone()
        cur.close()
        return row
    except Exception:
        traceback.print_exc()
        return None


def list_users_page(q=None, role=None, active=None, page=1, page_size=15):
    """
    Filters:
      - q: search by first_name, last_name, username, email
      - role: observer/operator/admin
      - active: True / False / None

    Returns:
      {page, total, data}
    """
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        where = ["1=1"]
        params = []

        if q:
            where.append("""
                (
                    LOWER(first_name) LIKE LOWER(%s)
                    OR LOWER(last_name) LIKE LOWER(%s)
                    OR LOWER(username) LIKE LOWER(%s)
                    OR LOWER(email) LIKE LOWER(%s)
                )
            """)
            like = f"%{q}%"
            params.extend([like, like, like, like])

        if role:
            where.append('"role" = %s')
            params.append(role)

        if active is not None:
            where.append("active = %s")
            params.append(active)

        where_sql = " AND ".join(where)

        cursor.execute(
            f"SELECT COUNT(*) AS cnt FROM public.users WHERE {where_sql}",
            tuple(params)
        )
        total_rows = cursor.fetchone()["cnt"] or 0
        total_pages = max(1, (total_rows + page_size - 1) // page_size)
        page = max(1, min(page, total_pages))
        offset = (page - 1) * page_size

        cursor.execute(f"""
            SELECT
                user_id,
                username,
                email,
                password_hash,
                "role"::text AS role,
                first_name,
                last_name,
                phone,
                emergency_contact,
                active,
                created_at
            FROM public.users
            WHERE {where_sql}
            ORDER BY created_at DESC, user_id DESC
            LIMIT %s OFFSET %s
        """, tuple(params + [page_size, offset]))

        rows = cursor.fetchall() or []
        cursor.close()
        return {"page": page, "total": total_pages, "data": rows}

    except Exception as e:
        print("list_users_page error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return {"page": 1, "total": 1, "data": []}


def update_user_status(user_id, active):
    """
    Update a user's active status.

    Args:
        user_id (int): The user's ID.
        active (bool): True for active, False for inactive.

    Returns:
        dict: {
            "success": True/False,
            "reason": "..."
        }
    """
    conn = None
    cursor = None

    if user_id is None:
        return {
            "success": False,
            "reason": "User ID is required."
        }

    if not isinstance(active, bool):
        return {
            "success": False,
            "reason": "Active must be a boolean value."
        }

    try:
        conn = db.get_db()
        cursor = db.get_cursor()

        sql = """
            UPDATE public.users
            SET active = %s
            WHERE user_id = %s
        """
        cursor.execute(sql, (active, user_id))

        if cursor.rowcount == 0:
            conn.rollback()
            return {
                "success": False,
                "reason": "User not found."
            }

        conn.commit()
        return {
            "success": True,
            "reason": "User status updated successfully."
        }

    except Exception as e:
        if conn:
            conn.rollback()
        return {
            "success": False,
            "reason": f"Database error: {str(e)}"
        }

    finally:
        if cursor:
            cursor.close()


def update_user_active(user_id: int, active: bool):
    """
    Update user's active status.
    """
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        cursor.execute("""
            UPDATE public.users
            SET active = %s
            WHERE user_id = %s
            RETURNING user_id;
        """, (active, user_id))
        row = cursor.fetchone()
        cursor.close()
        if conn:
            conn.commit()
        return True if row else False
    except Exception as e:
        print("update_user_active error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return False


def create_user(
        *,
        username,
        plain_password,
        email,
        role,
        first_name,
        last_name,
        phone=None,
        emergency_contact=None,
        active=True
):
    conn = db.get_db()
    cur = db.get_cursor()
    try:
        pw_hash = bcrypt.generate_password_hash(plain_password).decode("utf-8")
        cur.execute(
            """
            INSERT INTO public.users
                (
                    username,
                    email,
                    password_hash,
                    role,
                    first_name,
                    last_name,
                    phone,
                    emergency_contact,
                    active
                )
            VALUES
                (%s, %s, %s, %s::public.user_role, %s, %s, %s, %s, %s)
            RETURNING user_id;
            """,
            (
                username,
                email.lower(),
                pw_hash,
                role,
                first_name,
                last_name,
                phone,
                emergency_contact,
                active,
            ),
        )
        row = cur.fetchone()
        cur.close()
        conn.commit()
        return {"success": True, "user_id": row["user_id"]}
    except Exception as e:
        conn.rollback()
        msg = str(e).lower()
        print("create_user error:", e)
        traceback.print_exc()

        if "unique" in msg or "duplicate" in msg:
            return {"success": False, "reason": "Username or email already exists."}
        return {"success": False, "reason": "Registration failed (database error)."}


def update_user_profile(
        *,
        user_id,
        email,
        first_name,
        last_name,
        phone=None,
        emergency_contact=None
):
    conn = db.get_db()
    cur = db.get_cursor()
    try:
        cur.execute(
            """
            UPDATE public.users
            SET
                email = %s,
                first_name = %s,
                last_name = %s,
                phone = %s,
                emergency_contact = %s
            WHERE user_id = %s
            RETURNING user_id;
            """,
            (
                email.lower(),
                first_name,
                last_name,
                phone,
                emergency_contact,
                user_id,
            ),
        )
        row = cur.fetchone()
        cur.close()
        conn.commit()
        return True if row else False
    except Exception as e:
        conn.rollback()
        print("update_user_profile error:", e)
        traceback.print_exc()
        return False


def update_user_role(user_id: int, new_role: str):
    conn = db.get_db()
    cur = db.get_cursor()
    try:
        cur.execute(
            """
            UPDATE public.users
            SET role = %s::public.user_role
            WHERE user_id = %s
            RETURNING user_id;
            """,
            (new_role, user_id),
        )
        row = cur.fetchone()
        cur.close()
        conn.commit()
        return True if row else False
    except Exception as e:
        conn.rollback()
        print("update_user_role error:", e)
        traceback.print_exc()
        return False


def set_password(*, user_id, new_password):
    conn = db.get_db()
    cur = db.get_cursor()
    try:
        new_hash = bcrypt.generate_password_hash(new_password).decode("utf-8")
        cur.execute(
            """
            UPDATE public.users
            SET password_hash = %s
            WHERE user_id = %s
            RETURNING user_id;
            """,
            (new_hash, user_id),
        )
        row = cur.fetchone()
        cur.close()
        conn.commit()
        return True if row else False
    except Exception:
        conn.rollback()
        traceback.print_exc()
        return False


def verify_user_login(username: str, plain_password: str):
    """
    Verify username + password.
    Returns user row if valid, otherwise None.
    Note: inactive users are blocked here.
    """
    user = get_user_by_username(username)
    if not user:
        return None

    if not user.get("active"):
        return None

    if bcrypt.check_password_hash(user["password_hash"], plain_password):
        return user

    return None


def get_profile_progress(user_id: int) -> int:
    """
    Simple completeness score based on user fields:
      first_name, last_name, email, phone, emergency_contact
    """
    conn = db.get_db()
    cursor = db.get_cursor()
    try:
        cursor.execute("""
            SELECT
                first_name,
                last_name,
                email,
                phone,
                emergency_contact
            FROM public.users
            WHERE user_id = %s
        """, (user_id,))
        u = cursor.fetchone()
        cursor.close()

        if not u:
            return 0

        fields = [
            u.get("first_name"),
            u.get("last_name"),
            u.get("email"),
            u.get("phone"),
            u.get("emergency_contact"),
        ]
        filled = sum(1 for x in fields if x is not None and str(x).strip() != "")
        return int(round((filled / len(fields)) * 100))
    except Exception as e:
        print("get_profile_progress error:", e)
        traceback.print_exc()
        if conn:
            conn.rollback()
        return 0