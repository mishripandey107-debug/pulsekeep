import os
import uuid
from datetime import date

from flask import (Blueprint, abort, current_app, flash, redirect, render_template,
                   request, send_from_directory, session, url_for)
from werkzeug.utils import secure_filename

from models.medical_records import run
from utils.ocr import KEYWORDS, categorise, extract_text

reports = Blueprint("reports", __name__, url_prefix="/patient/reports")
CATEGORIES = [*KEYWORDS, "Other"]
SIGNATURES = {b"%PDF": ".pdf", b"\x89PNG": ".png", b"\xff\xd8\xff": ".jpg"}


@reports.before_request
def only_patients():
    if session.get("role") != "patient":
        return redirect(url_for("auth.login"))


def folder():
    path = os.path.join(current_app.root_path, "uploads")
    os.makedirs(path, exist_ok=True)
    return path


def own_report(report_id):
    rows = run("SELECT * FROM lab_reports WHERE id = %s AND patient_id = %s",
               (report_id, session["user_id"]), True)
    return rows[0] if rows else abort(404)


@reports.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        upload()
        return redirect(url_for("reports.index"))
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    sql, values = "SELECT * FROM lab_reports WHERE patient_id = %s", [session["user_id"]]
    if q:
        sql += " AND (title LIKE %s OR extracted_text LIKE %s)"
        values += [f"%{q}%"] * 2
    if category in CATEGORIES:
        sql += " AND category = %s"
        values.append(category)
    rows = run(sql + " ORDER BY report_date DESC", values, True)
    return render_template("reports.html", rows=rows, categories=CATEGORIES, q=q, chosen=category)


def upload():
    file = request.files.get("file")
    title = request.form.get("title", "").strip()[:150]
    try:
        report_date = date.fromisoformat(request.form.get("report_date", ""))
    except ValueError:
        report_date = None
    head = file.stream.read(4) if file else b""
    extension = next((ext for sign, ext in SIGNATURES.items() if head.startswith(sign)), None)
    if not title or not report_date or report_date > date.today() or not extension:
        flash("Add a title, a date (not in the future) and a PDF, PNG or JPG file.", "danger")
        return
    file.stream.seek(0)
    stored = uuid.uuid4().hex + extension
    path = os.path.join(folder(), stored)
    file.save(path)
    text = extract_text(path)
    category = request.form.get("category")
    if category not in CATEGORIES:
        category = categorise(title + " " + text)
    run("INSERT INTO lab_reports (patient_id, title, category, report_date, stored_filename, "
        "original_filename, extracted_text) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (session["user_id"], title, category, report_date, stored,
         secure_filename(file.filename)[:200] or stored, text))
    note = "" if text else " No text could be read from it."
    flash(f"Uploaded under {category}.{note}", "success")


@reports.route("/<int:report_id>/download")
def download(report_id):
    row = own_report(report_id)
    return send_from_directory(folder(), row["stored_filename"], as_attachment=True,
                               download_name=row["original_filename"])


@reports.route("/<int:report_id>/delete", methods=["POST"])
def delete(report_id):
    row = own_report(report_id)
    run("DELETE FROM lab_reports WHERE id = %s", (row["id"],))
    path = os.path.join(folder(), row["stored_filename"])
    if os.path.exists(path):
        os.remove(path)
    flash("Report deleted.", "success")
    return redirect(url_for("reports.index"))
