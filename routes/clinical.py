import os
import uuid
from datetime import date

from flask import (Blueprint, abort, flash, jsonify, redirect, render_template,
                   request, send_from_directory, session, url_for)
from werkzeug.utils import secure_filename

from models.access import has_access, log
from models.medical_records import run
from utils import storage
from routes.reports import SIGNATURES, folder

care = Blueprint("care", __name__, url_prefix="/care/<int:patient_id>")


@care.before_request
def check():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    patient_id, me = request.view_args["patient_id"], session["user_id"]
    allowed = patient_id == me if session["role"] == "patient" else has_access(me, patient_id)
    if not allowed:
        abort(403)


def rows(table, patient_id, order):
    return run(f"SELECT * FROM {table} WHERE patient_id = %s ORDER BY {order} DESC", (patient_id,), True)


@care.route("/")
def index(patient_id):
    if session["role"] == "doctor":
        log(session["user_id"], patient_id, "Prescriptions and readings viewed")
    return render_template("care.html", pid=patient_id, today=date.today(),
                           prescriptions=rows("prescriptions", patient_id, "prescribed_on"),
                           notes=rows("consultation_notes", patient_id, "visit_date"),
                           readings=rows("health_readings", patient_id, "reading_date"))


def text(name, size):
    return request.form.get(name, "").strip()[:size]


@care.route("/add/<kind>", methods=["POST"])
def add(patient_id, kind):
    me, is_doctor = session["user_id"], session["role"] == "doctor"
    if kind != "reading" and not is_doctor:
        abort(403)
    try:
        day = date.fromisoformat(text("day", 10))
        if day > date.today():
            raise ValueError
        if kind == "prescription" and text("medicine", 150):
            stored = original = None
            file = request.files.get("file")
            if file and file.filename:
                head = file.stream.read(4)
                extension = next((e for s, e in SIGNATURES.items() if head.startswith(s)), None)
                if not extension:
                    raise ValueError
                file.stream.seek(0)
                stored = uuid.uuid4().hex + extension
                original = secure_filename(file.filename)[:200] or stored
                file.save(os.path.join(folder(), stored))
                storage.put(stored, os.path.join(folder(), stored))
            run("INSERT INTO prescriptions (patient_id, doctor_id, medicine_name, dosage, instructions, "
                "prescribed_on, stored_filename, original_filename) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (patient_id, me, text("medicine", 150), text("dosage", 100), text("instructions", 2000),
                 day, stored, original))
        elif kind == "note" and text("notes", 5000):
            run("INSERT INTO consultation_notes (patient_id, doctor_id, visit_date, notes) VALUES (%s, %s, %s, %s)",
                (patient_id, me, day, text("notes", 5000)))
        elif kind == "reading" and text("test_name", 100):
            value = float(text("value", 20))
            if not 0 <= value < 10_000_000:
                raise ValueError
            run("INSERT INTO health_readings (patient_id, test_name, test_value, unit, reading_date) "
                "VALUES (%s, %s, %s, %s, %s)", (patient_id, text("test_name", 100), value, text("unit", 30), day))
        else:
            raise ValueError
        log(me, patient_id, f"Added {kind}")
        flash("Saved.", "success")
    except ValueError:
        flash("Please check the boxes. Dates cannot be in the future. Files must be PDF, PNG or JPG.", "danger")
    return redirect(url_for("care.index", patient_id=patient_id))


@care.route("/prescription/<int:item_id>/file")
def prescription_file(patient_id, item_id):
    found = run("SELECT * FROM prescriptions WHERE id = %s AND patient_id = %s", (item_id, patient_id), True)
    if not found or not found[0]["stored_filename"]:
        abort(404)
    log(session["user_id"], patient_id, "Prescription downloaded")
    return storage.send(found[0]["stored_filename"], found[0]["original_filename"])


@care.route("/readings.json")
def readings_json(patient_id):
    return jsonify([{"test": r["test_name"], "unit": r["unit"], "value": float(r["test_value"]),
                     "date": str(r["reading_date"])}
                    for r in reversed(rows("health_readings", patient_id, "reading_date"))])
