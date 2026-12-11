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
