import os
import time
import uuid
from functools import wraps

from flask import session, redirect, url_for, request, render_template
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename

from traptrack.constant import (ALLOWED_IMAGE_EXTS, EMAIL_RE, UPLOAD_DIR, USERNAME_RE)
from traptrack.dao import user_dao

"""
This module implements user management features, including signup/login/logout and profile management.
"""

bcrypt = Bcrypt()


def password_valid(pw: str) -> bool:
    """
    Password rules:
    - at least 8 characters
    - must contain at least 3 of the following 4 types:
      lowercase, uppercase, digit, special character
    """
    if not pw or len(pw) < 8:
        return False
    has_lower = any(c.islower() for c in pw)
    has_upper = any(c.isupper() for c in pw)
    has_digit = any(c.isdigit() for c in pw)
    has_other = any(not c.isalnum() for c in pw)
    return sum([has_lower, has_upper, has_digit, has_other]) >= 3


def validate_signup_form(form: dict):
    username = (form.get("username") or "").strip()
    password = form.get("password") or ""
    password2 = form.get("password2") or ""
    first_name = (form.get("first_name") or "").strip()
    last_name = (form.get("last_name") or "").strip()
    email = (form.get("email") or "").strip()
    phone = (form.get("phone") or "").strip()
    emergency_contact = (form.get("emergency_contact") or "").strip()

    if not USERNAME_RE.match(username):
        return {
            "success": False,
            "reason": "Username must be 3–50 characters and contain only letters, numbers, or underscore."
        }

    if not first_name:
        return {"success": False, "reason": "First name is required."}

    if len(first_name) > 50:
        return {"success": False, "reason": "First name must be no more than 50 characters."}

    if not last_name:
        return {"success": False, "reason": "Last name is required."}

    if len(last_name) > 50:
        return {"success": False, "reason": "Last name must be no more than 50 characters."}

    if not EMAIL_RE.match(email):
        return {"success": False, "reason": "Please provide a valid email address."}

    if len(email) > 100:
        return {"success": False, "reason": "Email must be no more than 100 characters."}

    if phone:
        if len(phone) > 20:
            return {"success": False, "reason": "Phone must be no more than 20 characters."}

        if not phone.isdigit():
            return {"success": False, "reason": "Phone must contain numbers only."}

    if emergency_contact and len(emergency_contact) > 100:
        return {"success": False, "reason": "Emergency contact must be no more than 100 characters."}

    if password != password2:
        return {"success": False, "reason": "Passwords do not match."}

    if not password_valid(password):
        return {
            "success": False,
            "reason": "Password must be at least 8 characters and include a mix of upper/lowercase letters, numbers, and symbols."
        }

    return {"success": True}


def login_user(username: str, password: str):
    user = user_dao.get_user_by_username(username)

    if not user:
        return {
            "success": False,
            "username_invalid": True,
            "password_invalid": False,
            "reason": "Invalid username or password."
        }

    if not user["active"]:
        return {
            "success": False,
            "username_invalid": False,
            "password_invalid": False,
            "reason": "Your account is inactive."
        }

    if not bcrypt.check_password_hash(user["password_hash"], password):
        return {
            "success": False,
            "username_invalid": False,
            "password_invalid": True,
            "reason": "Invalid username or password."
        }

    session["user_id"] = user["user_id"]
    session["role"] = user["role"]
    session["username"] = user["username"]
    session["full_name"] = f"{user['first_name']} {user['last_name']}"
    session["user_obj"] = user

    return {"success": True}


def logout_user():
    session.clear()


def current_user():
    uid = session.get("user_id")
    return user_dao.get_user_by_id(uid) if uid else None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def role_required(*roles):
    """
    Example:
        @role_required("Admin")
        @role_required("Admin", "Operator")
    """
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user_id") or session.get("role") not in roles:
                return render_template("auth/access_denied.html"), 403
            return view(*args, **kwargs)

        return wrapped

    return decorator


def role_home_url(role: str):
    if role == "Admin":
        return "/admin/home"
    if role == "Operator":
        return "/operator/home"
    return "/observer/home"


# ---------------- Image upload helpers ----------------

def save_profile_image(file_storage):
    """
    Keep this helper only if your project still needs image uploads elsewhere.
    The current Users table does not include a profile_image column.
    """
    if not file_storage or not file_storage.filename:
        return None, None

    filename = secure_filename(file_storage.filename)
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        return None, "Unsupported image type. Please upload PNG/JPG/WEBP."

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    new_name = f"{int(time.time())}_{uuid.uuid4().hex}{ext}"
    file_storage.save(os.path.join(UPLOAD_DIR, new_name))
    return new_name, None