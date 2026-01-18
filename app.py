import os
import sqlite3
import random
from flask import Flask, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- DATABASE INIT ----------------
def init_db():
    conn = sqlite3.connect(os.path.join(BASE_DIR, "database.db"))
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            prediction TEXT,
            confidence REAL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------------- DUMMY AI ----------------
def dummy_predict():
    classes = ["Normal", "Ischemic Stroke", "Hemorrhagic Stroke"]
    return random.choice(classes), round(random.uniform(85, 99), 2)

# ---------------- ROUTES ----------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    name = request.form["name"]
    age = request.form["age"]
    image = request.files["image"]

    filename = image.filename
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    image.save(save_path)

    result, confidence = dummy_predict()

    conn = sqlite3.connect(os.path.join(BASE_DIR, "database.db"))
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO patients (name, age, prediction, confidence) VALUES (?,?,?,?)",
        (name, age, result, confidence)
    )
    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        result=result,
        confidence=confidence,
        filename=filename
    )

if __name__ == "__main__":
    app.run(debug=True)
