"""
==========================================================
 MY WORKOUT PLAN - A Beginner-Friendly Flask Web App
==========================================================
Everything lives in this one file on purpose, so you can see
the whole flow: routes -> templates -> data -> back to routes.

Run it with:
    pip install flask
    python main.py

Then open: http://127.0.0.1:5000
==========================================================
"""

import json
import os
from flask import Flask, render_template_string, request, redirect, url_for, flash

# ----------------------------------------------------------
# 1) APP SETUP
# ----------------------------------------------------------
app = Flask(__name__)

# Flask needs a "secret_key" to sign session cookies.
# We use flash() messages (the "Saved!" popup), and flash
# messages are stored in the session, so this is required.
app.secret_key = "dev-secret-key-change-this-later"

# We will save the workout data as a JSON file sitting right
# next to main.py, so your edits survive restarting the app.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workout_data.json")


# ----------------------------------------------------------
# 2) DEFAULT WORKOUT DATA
# ----------------------------------------------------------
# This is only used the very first time you run the app
# (before workout_data.json exists). After that, the JSON
# file becomes the "source of truth".
DEFAULT_PLAN = {
    "1": {
        "title": "Upper A (Chest/Back Focus)",
        "exercises": [
            {"name": "Incline Bench Press (machine)", "sets": "4", "reps": "6-8"},
            {"name": "Seated Row", "sets": "4", "reps": "8-10"},
            {"name": "Flat Dumbbell Press", "sets": "3", "reps": "8-10"},
            {"name": "Lat Pulldown", "sets": "3", "reps": "10-12"},
            {"name": "Lateral Raises", "sets": "3", "reps": "12-15"},
            {"name": "Bicep Curls", "sets": "3", "reps": "10-12"},
            {"name": "Tricep Pushdown", "sets": "3", "reps": "10-12"},
        ],
    },
    "2": {
        "title": "Lower A (Heavy/Compound Focus)",
        "exercises": [
            {"name": "Squat (Barbell or Hack)", "sets": "4", "reps": "6-8"},
            {"name": "Romanian Deadlift", "sets": "4", "reps": "8-10"},
            {"name": "Leg Extension", "sets": "4", "reps": "10-12"},
            {"name": "Leg Curl", "sets": "4", "reps": "10-12"},
            {"name": "Standing Calf Raises", "sets": "4", "reps": "12-15"},
            {"name": "Hanging Leg Raises", "sets": "3", "reps": "12-15"},
            {"name": "Cable Crunch", "sets": "3", "reps": "12-15"},
        ],
    },
    "3": {
        "title": "Upper B (Shoulders/Arms Focus)",
        "exercises": [
            {"name": "Overhead Press (Barbell/Dumbbell)", "sets": "4", "reps": "6-8"},
            {"name": "Pull-ups or Assisted Pull-ups", "sets": "4", "reps": "8-10"},
            {"name": "Chest Fly (Machine/Cable)", "sets": "3", "reps": "10-12"},
            {"name": "Rear Delt Fly", "sets": "3", "reps": "12-15"},
            {"name": "Hammer Curls", "sets": "3", "reps": "10-12"},
            {"name": "Overhead Tricep Extension", "sets": "3", "reps": "10-12"},
            {"name": "Lateral Raises", "sets": "3", "reps": "12-15"},
        ],
    },
    "4": {
        "title": "Upper C (Push/Pull Mix)",
        "exercises": [
            {"name": "Flat Bench Press", "sets": "4", "reps": "6-8"},
            {"name": "Barbell Row", "sets": "4", "reps": "8-10"},
            {"name": "Incline Dumbbell Press", "sets": "3", "reps": "8-10"},
            {"name": "Single-Arm Lat Pulldown", "sets": "3", "reps": "10-12"},
            {"name": "Front Raises", "sets": "3", "reps": "12-15"},
            {"name": "Preacher Curls", "sets": "3", "reps": "10-12"},
            {"name": "Skull Crushers", "sets": "3", "reps": "10-12"},
        ],
    },
    "5": {
        "title": "Lower B (Volume/Accessory Focus)",
        "exercises": [
            {"name": "Leg Press", "sets": "4", "reps": "8-10"},
            {"name": "Bulgarian Split Squat", "sets": "3", "reps": "10-12"},
            {"name": "Hip Thrust", "sets": "4", "reps": "8-10"},
            {"name": "Seated Leg Curl", "sets": "4", "reps": "10-12"},
            {"name": "Seated Calf Raises", "sets": "4", "reps": "12-15"},
            {"name": "Plank", "sets": "3", "reps": "45-60 sec"},
            {"name": "Russian Twist or Cable Woodchopper", "sets": "3", "reps": "12-15"},
        ],
    },
}


# ----------------------------------------------------------
# 3) LOAD / SAVE HELPERS
# ----------------------------------------------------------
def load_plan():
    """Load the workout plan from workout_data.json if it exists,
    otherwise fall back to DEFAULT_PLAN."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return json.loads(json.dumps(DEFAULT_PLAN))  # quick "deep copy"


def save_plan(plan):
    """Write the current workout plan to workout_data.json."""
    with open(DATA_FILE, "w") as f:
        json.dump(plan, f, indent=2)


# This dictionary lives in memory while the app runs.
# Every time we change it, we also call save_plan() to persist it.
WORKOUT_PLAN = load_plan()


# ----------------------------------------------------------
# 4) CSS (shared look & feel, just plain text)
# ----------------------------------------------------------
PAGE_STYLE = """
<style>
  :root{
    --bg:#0f172a; --card:#1e293b; --accent:#6366f1; --accent2:#8b5cf6;
    --text:#e2e8f0; --muted:#94a3b8; --success:#22c55e; --danger:#ef4444;
  }
  *{ box-sizing:border-box; margin:0; padding:0; }
  body{
    font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
    background:linear-gradient(135deg,#0f172a,#1e1b4b);
    color:var(--text); min-height:100vh; padding:24px;
  }
  .container{ max-width:900px; margin:0 auto; }
  h1{ text-align:center; font-size:2.1rem; margin-bottom:8px; }
  p.subtitle{ text-align:center; color:var(--muted); margin-bottom:36px; }
  .day-grid{
    display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:18px;
  }
  .day-btn{
    display:block; text-decoration:none; color:white; text-align:center;
    padding:28px 16px; border-radius:16px; font-weight:600; font-size:1.1rem;
    background:linear-gradient(135deg,var(--accent),var(--accent2));
    box-shadow:0 4px 14px rgba(99,102,241,.3);
    transition:transform .15s ease, box-shadow .15s ease;
  }
  .day-btn:hover{ transform:translateY(-4px); box-shadow:0 10px 24px rgba(99,102,241,.45); }
  .day-btn small{ display:block; font-weight:400; font-size:.82rem; margin-top:6px; opacity:.9; }
  .card{ background:var(--card); border-radius:16px; padding:28px; margin-top:10px;
         box-shadow:0 4px 20px rgba(0,0,0,.3); }
  .back-link{ display:inline-block; margin-bottom:18px; color:var(--accent);
              text-decoration:none; font-weight:600; }
  .back-link:hover{ text-decoration:underline; }
  label{ font-size:.85rem; color:var(--muted); }
  table{ width:100%; border-collapse:collapse; margin-top:10px; }
  th,td{ padding:10px 8px; text-align:left; border-bottom:1px solid #334155; }
  th{ color:var(--muted); font-size:.78rem; text-transform:uppercase; letter-spacing:.05em; }
  input[type=text]{
    width:100%; padding:8px 10px; border-radius:8px; border:1px solid #334155;
    background:#0f172a; color:var(--text); font-size:.95rem;
  }
  input:focus{ outline:2px solid var(--accent); }
  .remove-btn{
    background:var(--danger); color:white; border:none; width:32px; height:32px;
    border-radius:8px; cursor:pointer; font-weight:700;
  }
  .remove-btn:hover{ opacity:.85; }
  .actions{ display:flex; gap:12px; margin-top:22px; flex-wrap:wrap; }
  .btn{ border:none; padding:12px 22px; border-radius:10px; font-weight:600;
        cursor:pointer; font-size:.95rem; transition:opacity .15s ease; }
  .btn-primary{ background:var(--success); color:#062b13; }
  .btn-secondary{ background:#334155; color:var(--text); }
  .btn:hover{ opacity:.85; }
  .flash{
    background:rgba(34,197,94,.15); border:1px solid var(--success);
    color:var(--success); padding:12px 16px; border-radius:10px;
    margin-bottom:18px; font-weight:600;
  }
  @media (max-width:600px){
    table{ display:block; overflow-x:auto; white-space:nowrap; }
  }
</style>
"""

# ----------------------------------------------------------
# 5) HTML TEMPLATES (Jinja2, fed straight to render_template_string)
# ----------------------------------------------------------
HOME_TEMPLATE = PAGE_STYLE + """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>My Workout Plan</title>
</head>
<body>
  <div class="container">
    <h1>My Workout Plan</h1>
    <p class="subtitle">3 Upper / 2 Lower split &mdash; pick a day to view or edit it</p>

    <div class="day-grid">
      {% for day_id, day in plan.items() %}
        <a class="day-btn" href="{{ url_for('day_detail', day_id=day_id) }}">
          Day {{ day_id }}
          <small>{{ day.title }}</small>
        </a>
      {% endfor %}
    </div>
  </div>
</body>
</html>
"""

DAY_TEMPLATE = PAGE_STYLE + """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Day {{ day_id }} - {{ day.title }}</title>
</head>
<body>
  <div class="container">
    <a class="back-link" href="{{ url_for('home') }}">&larr; Back to all days</a>

    {% with messages = get_flashed_messages() %}
      {% if messages %}
        {% for m in messages %}
          <div class="flash">{{ m }}</div>
        {% endfor %}
      {% endif %}
    {% endwith %}

    <div class="card">
      <form method="POST" action="{{ url_for('update_day', day_id=day_id) }}">
        <label for="title">Day title</label><br>
        <input type="text" id="title" name="title" value="{{ day.title }}"
               style="margin:6px 0 22px; font-size:1.05rem; font-weight:600;">

        <table id="exercise-table">
          <thead>
            <tr>
              <th>Exercise</th>
              <th style="width:90px;">Sets</th>
              <th style="width:110px;">Reps</th>
              <th style="width:40px;"></th>
            </tr>
          </thead>
          <tbody>
            {% for ex in day.exercises %}
            <tr>
              <td><input type="text" name="name" value="{{ ex.name }}"></td>
              <td><input type="text" name="sets" value="{{ ex.sets }}"></td>
              <td><input type="text" name="reps" value="{{ ex.reps }}"></td>
              <td><button type="button" class="remove-btn" onclick="this.closest('tr').remove()">&times;</button></td>
            </tr>
            {% endfor %}
          </tbody>
        </table>

        <div class="actions">
          <button type="button" class="btn btn-secondary" onclick="addRow()">+ Add Exercise</button>
          <button type="submit" class="btn btn-primary">Save Changes</button>
        </div>
      </form>
    </div>
  </div>

  <script>
    // Adds a blank row of inputs to the table.
    // This happens entirely in the browser - nothing is sent
    // to Flask until you click "Save Changes".
    function addRow() {
      const tbody = document.querySelector("#exercise-table tbody");
      const row = document.createElement("tr");
      row.innerHTML = `
        <td><input type="text" name="name" value=""></td>
        <td><input type="text" name="sets" value=""></td>
        <td><input type="text" name="reps" value=""></td>
        <td><button type="button" class="remove-btn" onclick="this.closest('tr').remove()">&times;</button></td>
      `;
      tbody.appendChild(row);
    }
  </script>
</body>
</html>
"""


# ----------------------------------------------------------
# 6) ROUTES
# ----------------------------------------------------------
@app.route("/")
def home():
    """Home page: shows the 5 day buttons."""
    return render_template_string(HOME_TEMPLATE, plan=WORKOUT_PLAN)


@app.route("/day/<int:day_id>")
def day_detail(day_id):
    """Shows one day's exercises in an editable form."""
    day_key = str(day_id)
    if day_key not in WORKOUT_PLAN:
        return "Day not found", 404
    day = WORKOUT_PLAN[day_key]
    return render_template_string(DAY_TEMPLATE, day=day, day_id=day_id)


@app.route("/update/<int:day_id>", methods=["POST"])
def update_day(day_id):
    """Receives the edited form and saves it."""
    day_key = str(day_id)
    if day_key not in WORKOUT_PLAN:
        return "Day not found", 404

    new_title = request.form.get("title", "").strip()

    # Because every exercise row uses the SAME input "name"
    # (name="name", name="sets", name="reps"), getlist() returns
    # them all, in the same order they appear in the form.
    names = request.form.getlist("name")
    sets_list = request.form.getlist("sets")
    reps_list = request.form.getlist("reps")

    new_exercises = []
    for name, sets, reps in zip(names, sets_list, reps_list):
        if name.strip() == "":
            continue  # skip empty rows
        new_exercises.append({
            "name": name.strip(),
            "sets": sets.strip(),
            "reps": reps.strip(),
        })

    WORKOUT_PLAN[day_key]["title"] = new_title or WORKOUT_PLAN[day_key]["title"]
    WORKOUT_PLAN[day_key]["exercises"] = new_exercises

    save_plan(WORKOUT_PLAN)  # write to workout_data.json
    flash("Workout saved successfully!")

    return redirect(url_for("day_detail", day_id=day_id))


# ----------------------------------------------------------
# 7) ENTRY POINT
# ----------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)