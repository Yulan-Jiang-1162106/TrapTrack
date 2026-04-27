import os
from flask import Flask, render_template, request, redirect, url_for, session

from . import admin, db, observer, operator
from traptrack.dao import user_dao
import re
from flask import jsonify
from .admin_users import admin_users_bp
from .admin_lines import admin_lines_bp
from .admin_traps import admin_traps_bp
from .admin_data_manage import admin_data_manage_bp
from .trap import trap_bp
from .catch import catch_bp
from .sighting import sighting_bp
from traptrack.operator import operator_bp
from traptrack.observer import observer_bp
from traptrack.knowledge import knowledge_bp


from .user import (
    login_user,
    logout_user,
    validate_signup_form,
    current_user,
    login_required,
    save_profile_image,
    role_home_url,
    password_valid,
)

"""
This module initializes the Flask application, sets up the database connection,
and registers the blueprints for different modules. It also defines routes for
user authentication and profile management.
"""

def is_valid_email(email: str) -> bool:
    if not email:
        return False

    email = email.strip()

    # check the email format using a simple regex pattern
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return re.match(pattern, email) is not None


def create_app():
    app = Flask(__name__)
    app.secret_key = "for-assessment"

    app_env = os.environ.get("APP_ENV", "pythonanywhere")

    if app_env.lower() == "local":
         from . import connect as connect
    else:
         from . import connect_pa as connect
         
    # register blueprints
    app.register_blueprint(admin_users_bp)
    app.register_blueprint(admin_lines_bp)
    app.register_blueprint(admin_traps_bp)
    app.register_blueprint(admin_data_manage_bp)
    app.register_blueprint(trap_bp)
    app.register_blueprint(catch_bp)
    app.register_blueprint(sighting_bp)
    app.register_blueprint(operator_bp)
    app.register_blueprint(observer_bp)
    app.register_blueprint(knowledge_bp)
    admin.register_routes(app)

    operator.register_routes(app)

    # initialize database connection
    db.init_db(
        app=app,
        user=connect.dbuser,
        password=connect.dbpass,
        host=connect.dbhost,
        database=connect.dbname,
        port=connect.dbport,
    )



    @app.get("/access_denied")
    def access_denied():
        return render_template("auth/access_denied.html"), 403


    @app.get("/index")
    def index():
        return render_template("auth/home.html", active_page="index")

    @app.get("/")
    def home():
        role = session.get("role")
        if role is None:
            return render_template("auth/home.html")
        return redirect(role_home_url(role))

    @app.context_processor
    def inject_login_reminders():
        reminders = []
        if session.get("role") == "volunteer" and session.get("show_login_reminders"):
            uid = session.get("user_id")
        return {"login_reminders": reminders}

    # Login 
    @app.get("/login")
    def login():
        return render_template(
            "auth/login.html",
            login_username="",
            username_invalid=False,
            password_invalid=False,
            error=None,
        )

    @app.post("/login")
    def login_submit():
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        resp = login_user(username, password)
        if resp["success"]:
            next_url = request.args.get("next")
            return redirect(next_url or role_home_url(session.get("role")))

        return render_template(
            "auth/login.html",
            login_username=username,
            username_invalid=resp.get("username_invalid", False),
            password_invalid=resp.get("password_invalid", False),
            error=resp.get("reason"),
        )

    @app.get("/logout")
    def logout():
        logout_user()
        return redirect(url_for("home"))

    # Signup 
    @app.get("/signup")
    def signup():
        return render_template("auth/signup.html", form={}, error=None)

    @app.post("/signup")
    def signup_submit():
        form = {
            "username": (request.form.get("username") or "").strip(),
            "first_name": (request.form.get("first_name") or "").strip(),
            "last_name": (request.form.get("last_name") or "").strip(),
            "email": (request.form.get("email") or "").strip(),
            "phone": (request.form.get("phone") or "").strip(),
            "emergency_contact": (request.form.get("emergency_contact") or "").strip(),
            "password": request.form.get("password") or "",
            "password2": request.form.get("password2") or "",
        }

        v = validate_signup_form(form)
        if not v["success"]:
            return render_template("auth/signup.html", form=form, error=v["reason"])

        resp = user_dao.create_user(
            username=form["username"],
            plain_password=form["password"],
            email=form["email"],
            first_name=form["first_name"],
            last_name=form["last_name"],
            phone=form["phone"],
            emergency_contact=form["emergency_contact"],
            role="Observer",
            active=True,
        )

        if resp["success"]:
            return render_template(
                "auth/result.html",
                resp={
                    "success": True,
                    "message": "Account created successfully. Please log in.",
                    "goback_func": "window.location.href='/login'",
                },
            )

        return render_template(
            "auth/signup.html",
            form=form,
            error=resp.get("reason", "Registration failed."),
        )

    #  Profile
    # Profile
    @app.get("/profile")
    @login_required
    def profile():
        user = current_user()
        if not user:
            return redirect(url_for("login"))

        return render_template(
            "auth/profile.html",
            user=user,
            errors={},
            form={},
            is_editing=False,
        )

    @app.get("/profile/edit")
    @login_required
    def profile_edit():
        user = current_user()
        if not user:
            return redirect(url_for("login"))

        return render_template(
            "auth/profile.html",
            user=user,
            errors={},
            form={},
            is_editing=True,
        )

    @app.get("/profile/<int:user_id>/edit")
    @login_required
    def profile_edit_other(user_id):
        """
        Prevent users from editing another user's profile by guessing a URL.
        """
        if session.get("user_id") != user_id:
            return render_template(
                "auth/result.html",
                resp={
                    "success": False,
                    "message": "Access denied.",
                    "goback_func": "window.history.back()",
                },
            )

        return redirect(url_for("profile_edit"))



    @app.post("/profile/edit")
    @login_required
    def profile_update():
        user = current_user()
        if not user:
            return jsonify({"success": False, "message": "Please log in again."}), 401

        first_name = (request.form.get("first_name") or "").strip()
        last_name = (request.form.get("last_name") or "").strip()
        email = (request.form.get("email") or "").strip()
        phone = (request.form.get("phone") or "").strip()
        emergency_contact = (request.form.get("emergency_contact") or "").strip()

        errors = {}

        if not first_name:
            errors["first_name"] = "First name is required."
        elif len(first_name) > 50:
            errors["first_name"] = "First name must be 50 characters or fewer."

        if not last_name:
            errors["last_name"] = "Last name is required."
        elif len(last_name) > 50:
            errors["last_name"] = "Last name must be 50 characters or fewer."

        if not email:
            errors["email"] = "Email is required."
        elif len(email) > 100:
            errors["email"] = "Email must be 100 characters or fewer."
        elif not is_valid_email(email):
            errors["email"] = "Please enter a valid email address."

        if phone and len(phone) > 20:
            errors["phone"] = "Phone number must be 20 characters or fewer."

        if emergency_contact and len(emergency_contact) > 100:
            errors["emergency_contact"] = "Emergency contact must be 100 characters or fewer."

        import re
        if phone and not re.fullmatch(r"[0-9+\-() ]{1,20}", phone):
            errors["phone"] = "Phone number can only contain digits, spaces, +, -, and parentheses."

        if errors:
            return jsonify({
                "success": False,
                "message": "Please correct the highlighted fields.",
                "errors": errors
            }), 400

        ok = user_dao.update_user_profile(
            user_id=user["user_id"],
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone or None,
            emergency_contact=emergency_contact or None,
        )

        if ok:
            return jsonify({
                "success": True,
                "message": "Profile updated successfully."
            })

        return jsonify({
            "success": False,
            "message": "Profile update failed (email may already exist)."
        }), 500

    # Change password
    @app.get("/change-password")
    @login_required
    def change_password_page():
        return render_template("auth/change_password.html", error=None)

    @app.post("/change-password")
    @login_required
    def change_password_submit():
        old_password = request.form.get("old_password") or ""
        new_password = request.form.get("new_password") or ""
        new_password2 = request.form.get("new_password2") or ""

        if new_password != new_password2:
            return render_template(
                "auth/change_password.html",
                error="New passwords do not match.",
            )

        user = user_dao.get_user_by_id(session["user_id"])
        if not user:
            return render_template("auth/change_password.html", error="User not found.")

        if not user_dao.bcrypt.check_password_hash(user["password_hash"], old_password):
            return render_template(
                "auth/change_password.html",
                error="Current password is incorrect.",
            )

        if old_password == new_password:
            return render_template(
                "auth/change_password.html",
                error="New password cannot be the same as the current password.",
            )

        if not password_valid(new_password):
            return render_template(
                "auth/change_password.html",
                error="New password must be at least 8 characters and include a mix of types (upper/lower/digit/symbol).",
            )

        ok = user_dao.set_password(
            user_id=session["user_id"],
            new_password=new_password,
        )
        if ok:
            logout_user()
            return render_template(
                "auth/result.html",
                resp={
                    "success": True,
                    "message": "Password changed.",
                    "goback_func": "window.location.href='/profile'",
                },
            )
        return render_template(
            "auth/change_password.html",
            error="Failed to change password.",
        )

    return app