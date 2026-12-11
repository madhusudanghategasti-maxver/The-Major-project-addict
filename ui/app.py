"""
Flask backend for the MindGuard UI.

Run:
    pip install flask flask-cors joblib pandas
    python app.py
Then open http://127.0.0.1:5000/
"""
import os

import flask
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# static_folder=None: we serve the UI files ourselves (see serve_file below)
app = flask.Flask(__name__, static_folder=None)

# Only these file types can be downloaded from the browser,
# so app.py and model.joblib are never exposed.
ALLOWED_EXTENSIONS = {".html", ".css", ".js"}


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


# ===== Pages =====
@app.route("/")
def index():
    return flask.send_from_directory(BASE_DIR, "index.html")


# Serves home.html, predict.html, result.html, tips.html, style.css, app.js
# so links like href="home.html" and src="app.js" work as written.
@app.route("/<path:filename>")
def serve_file(filename):
    if os.path.splitext(filename)[1].lower() not in ALLOWED_EXTENSIONS:
        flask.abort(404)
    return flask.send_from_directory(BASE_DIR, filename)


# ===== Model =====
# Load your trained model (change the file name to yours)
model = joblib.load("D:/major-project/The-Major-project-addict/model.joblib")

# Column order MUST match what your model was trained on
FEATURES = [
    "age",
    "gender",
    "screen",
    "social",
    "gaming",
    "work",
    "notifications",
    "sleep",
    "stress",
    "opens",
    "impact",
    "weekend",
]

GENDER_MAP = {"Male": 0, "Female": 1, "Other": 2}
LEVEL_MAP = {"Low": 0, "Moderate": 1, "High": 2}


@app.route("/predict", methods=["POST"])
def predict():
    data = flask.request.get_json(silent=True)
    if not data:
        return flask.jsonify({"error": "Send JSON data"}), 400

    missing = [f for f in FEATURES if f not in data]
    if missing:
        return flask.jsonify({"error": "Missing fields: " + ", ".join(missing)}), 400

    data["gender"] = GENDER_MAP.get(data["gender"], 0)
    data["stress"] = LEVEL_MAP.get(data["stress"], 1)
    data["impact"] = LEVEL_MAP.get(data["impact"], 1)

    row = pd.DataFrame([data])[FEATURES]

    label = int(model.predict(row)[0])
    probability = float(model.predict_proba(row)[0][1])

    if probability >= 0.65:
        risk = "High"
    elif probability >= 0.35:
        risk = "Moderate"
    else:
        risk = "Low"

    return flask.jsonify({"label": label, "risk": risk, "probability": probability})


if __name__ == "__main__":
    app.run(debug=True)