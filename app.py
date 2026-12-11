from flask import Flask, render_template
from flask_wtf import CSRFProtect

from config import Config
from routes.access import access
from routes.auth import auth
from routes.clinical import care
from routes.doctor import doctor
from routes.patient import patient
from routes.reports import reports

app = Flask(__name__)
app.config.from_object(Config)
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024
CSRFProtect(app)
for blueprint in (auth, access, care, doctor, patient, reports):
    app.register_blueprint(blueprint)


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)


@app.route("/health")
def health():
    import os
    from utils.database import get_connection
    names = ["SECRET_KEY", "MYSQL_HOST", "MYSQL_PORT", "MYSQL_USER", "MYSQL_PASSWORD",
             "MYSQL_DATABASE", "MYSQL_SSL", "COOKIE_SECURE"]
    lines = [f"{name}: {'found' if os.getenv(name) else 'MISSING'}" for name in names]
    lines.append("VERCEL_ENV: " + os.getenv("VERCEL_ENV", "not on Vercel"))
    try:
        get_connection().close()
        lines.append("DATABASE: connected")
    except Exception as error:
        lines.append(f"DATABASE: failed ({type(error).__name__} {getattr(error, 'errno', '')})")
    return "<br>".join(lines)
