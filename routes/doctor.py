import os

from flask import (Blueprint, abort, current_app, flash, redirect, render_template,
                   request, send_from_directory, session, url_for)

from models.access import has_access, log
from models.medical_records import SECTIONS, run

doctor = Blueprint("doctor", __name__, url_prefix="/doctor")


@doctor.before_request
def only_doctors():
    if session.get("role") != "doctor":
        return redirect(url_for("auth.login"))


@doctor.route("/")
def home():
    code = request.args.get("code", "").strip().upper()
    if code:
        found = run("SELECT user_id FROM patient_profiles WHERE patient_code = %s", (code,), True)
        if found and has_access(session["user_id"], found[0]["user_id"]):
            return redirect(url_for("doctor.view", patient_id=found[0]["user_id"]))
        flash("No record you are allowed to open has that Patient ID.", "danger")
    patients = run("SELECT u.id, u.full_name, pp.patient_code FROM access_permissions p "
                   "JOIN users u ON u.id = p.patient_id JOIN patient_profiles pp ON pp.user_id = u.id "
                   "WHERE p.doctor_id = %s AND p.status = 'granted'", (session["user_id"],), True)
    return render_template("doctor_dashboard.html", patients=patients)


def check(patient_id):
    if not has_access(session["user_id"], patient_id):
        abort(403)


@doctor.route("/patient/<int:patient_id>")
def view(patient_id):
    check(patient_id)
    info = run("SELECT u.full_name, p.* FROM patient_profiles p JOIN users u ON u.id = p.user_id "
               "WHERE p.user_id = %s", (patient_id,), True)[0]
    records = {key: run(f"SELECT * FROM {s['table']} WHERE patient_id = %s", (patient_id,), True)
               for key, s in SECTIONS.items()}
    reports = run("SELECT * FROM lab_reports WHERE patient_id = %s ORDER BY report_date DESC", (patient_id,), True)
    log(session["user_id"], patient_id, "Record viewed")
    return render_template("patient_view.html", info=info, records=records, sections=SECTIONS, reports=reports)


@doctor.route("/patient/<int:patient_id>/report/<int:report_id>")
def download(patient_id, report_id):
    check(patient_id)
    rows = run("SELECT * FROM lab_reports WHERE id = %s AND patient_id = %s", (report_id, patient_id), True)
    if not rows:
        abort(404)
    log(session["user_id"], patient_id, "Report downloaded", rows[0]["title"])
    return send_from_directory(os.path.join(current_app.root_path, "uploads"), rows[0]["stored_filename"],
                               as_attachment=True, download_name=rows[0]["original_filename"])
