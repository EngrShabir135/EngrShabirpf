from flask import Flask, render_template, request, redirect, url_for, flash
import csv, os, json
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PROJECTS_JSON = os.path.join(DATA_DIR, "projects.json")
MESSAGES_CSV = os.path.join(DATA_DIR, "messages.csv")

# Load projects once at startup (you can also reload on each request if you prefer)
def load_projects():
    try:
        with open(PROJECTS_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

@app.context_processor
def inject_now():
    return {"year": datetime.now().year}

@app.route("/")
def home():
    projects = load_projects()[:3]  # show a few featured
    return render_template("index.html", projects=projects)

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/projects")
def projects():
    projects = load_projects()
    return render_template("projects.html", projects=projects)

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        email = request.form.get("email","").strip()
        subject = request.form.get("subject","").strip()
        message = request.form.get("message","").strip()

        if not name or not email or not message:
            flash("Please fill in your name, email, and message.", "error")
            return redirect(url_for("contact"))

        is_new = not os.path.exists(MESSAGES_CSV)
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(MESSAGES_CSV, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if is_new:
                writer.writerow(["timestamp","name","email","subject","message"])
            writer.writerow([datetime.now().isoformat(timespec="seconds"), name, email, subject, message])

        flash("Thanks! Your message has been received.", "success")
        return redirect(url_for("contact"))
    return render_template("contact.html")

if __name__ == "__main__":
    # For local development
    app.run(debug=True)
