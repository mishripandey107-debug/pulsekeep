from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from models.access import log
from models.medical_records import run

access = Blueprint("access", __name__, url_prefix="/patient/access")


@access.before_request
def only_patients():
    if session.get("role") != "patient":
        return redirect(url_for("auth.login"))


@access.route("/", methods=["GET", "POST"])
def index():
    me = session["user_id"]
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        found = run("SELECT id, full_name FROM users WHERE email = %s AND role = 'doctor'", (email,), True)
        if found:
            run("INSERT INTO access_permissions (patient_id, doctor_id, status, granted_at) "
                "VALUES (%s, %s, 'granted', NOW()) ON DUPLICATE KEY UPDATE status = 'granted', "
                "granted_at = NOW(), revoked_at = NULL", (me, found[0]["id"]))
            log(me, me, "Access granted", found[0]["full_name"])
            flash("Access given.", "success")
        else:
            flash("No doctor is registered with that email.", "danger")
        return redirect(url_for("access.index"))
    doctors = run("SELECT p.doctor_id, p.status, u.full_name, u.email, d.specialization "
                  "FROM access_permissions p JOIN users u ON u.id = p.doctor_id "
                  "JOIN doctor_profiles d ON d.user_id = p.doctor_id WHERE p.patient_id = %s", (me,), True)
    logs = run("SELECT l.created_at, l.action, l.details, u.full_name FROM activity_logs l "
               "LEFT JOIN users u ON u.id = l.actor_id WHERE l.patient_id = %s "
               "ORDER BY l.id DESC LIMIT 50", (me,), True)
    return render_template("permissions.html", doctors=doctors, logs=logs)


@access.route("/<int:doctor_id>/revoke", methods=["POST"])
def revoke(doctor_id):
    me = session["user_id"]
    run("UPDATE access_permissions SET status = 'revoked', revoked_at = NOW() "
        "WHERE patient_id = %s AND doctor_id = %s", (me, doctor_id))
    log(me, me, "Access removed", f"Doctor number {doctor_id}")
    flash("Access removed.", "success")
    return redirect(url_for("access.index"))
