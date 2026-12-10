import mysql.connector
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from models.user import create_user, find_by_email, get_patient_code

auth = Blueprint("auth", __name__)
LIMITS = {"full_name": 100, "email": 150, "specialization": 100, "license_number": 50, "hospital": 150}


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data = {key: request.form.get(key, "").strip()[:size] for key, size in LIMITS.items()}
        data["email"] = data["email"].lower()
        data["password"] = request.form.get("password", "")
        data["role"] = request.form.get("role", "")
        required = ["full_name", "email", "password"]
        if data["role"] == "doctor":
            required += ["specialization", "license_number"]
        if data["role"] not in ("patient", "doctor") or not all(data[k] for k in required):
            flash("Please fill in all the required boxes.", "danger")
        elif "@" not in data["email"] or len(data["password"]) < 8:
            flash("Use a real email and a password of 8 or more characters.", "danger")
        else:
            try:
                create_user(data)
                flash("Account created. Please log in.", "success")
                return redirect(url_for("auth.login"))
            except mysql.connector.IntegrityError:
                flash("That email is already registered.", "danger")
    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = find_by_email(request.form.get("email", "").strip().lower())
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()
            session.update(user_id=user["id"], name=user["full_name"], role=user["role"])
            return redirect(url_for("auth.dashboard"))
        flash("Wrong email or password.", "danger")
    return render_template("login.html")


@auth.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    if session["role"] == "patient":
        return redirect(url_for("patient.home"))
    if session["role"] == "doctor":
        return redirect(url_for("doctor.home"))
    code = get_patient_code(session["user_id"]) if session["role"] == "patient" else None
    return render_template("dashboard.html", patient_code=code)


@auth.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))
