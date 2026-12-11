import io
from pathlib import Path

from flask import abort, send_file

from models.medical_records import run


def put(name, path):
    run("INSERT INTO stored_files (name, data) VALUES (%s, %s)", (name, Path(path).read_bytes()))


def send(name, download_name):
    rows = run("SELECT data FROM stored_files WHERE name = %s", (name,), True)
    if not rows:
        abort(404)
    return send_file(io.BytesIO(bytes(rows[0]["data"])), as_attachment=True, download_name=download_name)


def remove(name):
    run("DELETE FROM stored_files WHERE name = %s", (name,))
