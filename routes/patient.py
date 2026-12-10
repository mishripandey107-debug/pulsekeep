from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from models.medical_records import SECTIONS, run

patient = Blueprint("patient", __name__, url_prefix="/patient")
PROFILE = [("date_of_birth", "Date of birth", "date"), ("gender", "Gender", "text"),
           ("phone", "Phone", "text"), ("address", "Address", "text"),
           ("emergency_contact", "Emergency contact", "text"), ("blood_group", "Blood group", "text"),
           ("height_cm", "Height (cm)", "number"), ("weight_kg", "Weight (kg)", "number")]
SIZES = {"gender": 20, "phone": 20, "blood_group": 5, "status": 30, "dose": 30,
         "allergen": 100, "vaccine_name": 100, "emergency_contact": 100}


@patient.before_request
def only_patients():
    if session.get("role") != "patient":
        return redirect(url_for("auth.login"))


def clean(name, kind):
    value = request.form.get(name, "").strip()
    if not value:
        return None
    if kind == "date":
        if date.fromisoformat(value) > date.today():
            raise ValueError
    elif kind == "number":
        if not 0 < float(value) < 1000:
            raise ValueError
    elif kind == "select":
        if value not in ("mild", "moderate", "severe"):
            raise ValueError
    return value[:SIZES.get(name, 150)]


@patient.route("/")
def home():
    me = session["user_id"]
    code = run("SELECT patient_code FROM patient_profiles WHERE user_id = %s", (me,), True)[0]["patient_code"]
    counts = {key: run(f"SELECT COUNT(*) AS n FROM {s['table']} WHERE patient_id = %s", (me,), True)[0]["n"]
              for key, s in SECTIONS.items()}
    return render_template("patient_dashboard.html", code=code, counts=counts, sections=SECTIONS)


@patient.route("/profile", methods=["GET", "POST"])
def profile():
    me = session["user_id"]
    if request.method == "POST":
        try:
            values = [clean(name, kind) for name, _, kind in PROFILE]
            columns = ", ".join(f"{name} = %s" for name, _, _ in PROFILE)
            run(f"UPDATE patient_profiles SET {columns} WHERE user_id = %s", (*values, me))
            flash("Profile saved.", "success")
            return redirect(url_for("patient.profile"))
        except ValueError:
            flash("Please check the date and numbers.", "danger")
    row = run("SELECT * FROM patient_profiles WHERE user_id = %s", (me,), True)[0]
    return render_template("profile.html", fields=PROFILE, row=row)


@patient.route("/records/<key>", methods=["GET", "POST"])
def records(key):
    section = SECTIONS.get(key) or abort(404)
    table, fields, me = section["table"], section["fields"], session["user_id"]
    if request.method == "POST":
        try:
            values = [clean(name, kind) for name, _, kind, _ in fields]
            if any(need and value is None for (_, _, _, need), value in zip(fields, values)):
                raise ValueError
            columns = ", ".join(f[0] for f in fields)
            marks = ", ".join(["%s"] * (len(fields) + 1))
            run(f"INSERT INTO {table} (patient_id, {columns}) VALUES ({marks})", (me, *values))
            flash("Added.", "success")
        except ValueError:
            flash("Please check the boxes and try again.", "danger")
        return redirect(url_for("patient.records", key=key))
    rows = run(f"SELECT * FROM {table} WHERE patient_id = %s ORDER BY id DESC", (me,), True)
    return render_template("records.html", key=key, section=section, rows=rows)


@patient.route("/records/<key>/<int:record_id>/delete", methods=["POST"])
def delete(key, record_id):
    section = SECTIONS.get(key) or abort(404)
    run(f"DELETE FROM {section['table']} WHERE id = %s AND patient_id = %s", (record_id, session["user_id"]))
    flash("Deleted.", "success")
    return redirect(url_for("patient.records", key=key))
