import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, request, render_template_string

app = Flask(__name__)

DATA_FILE = Path(os.environ.get("DATA_FILE", "/data/history.json"))

HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Love Calculator</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; max-width: 640px; margin: 3rem auto; padding: 0 1rem; }
    form { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 1.5rem; }
    input, button { padding: 0.65rem 0.9rem; border-radius: 8px; border: 1px solid #334155; font-size: 1rem; }
    input { background: #1e293b; color: #f8fafc; flex: 1 1 180px; }
    button { background: #e11d48; color: #fff; border: none; cursor: pointer; font-weight: 600; }
    .card { background: #1e293b; padding: 1.25rem; border-radius: 10px; margin-bottom: 1.5rem; }
    .score { font-size: 2.25rem; font-weight: 700; color: #fb7185; }
    ul { list-style: none; padding: 0; }
    li { padding: 0.5rem 0; border-bottom: 1px solid #334155; font-size: 0.95rem; }
  </style>
</head>
<body>
  <h1>Love Calculator</h1>
  <form method="POST">
    <input name="name1" placeholder="First name" required>
    <input name="name2" placeholder="Second name" required>
    <button type="submit">Calculate</button>
  </form>

  {% if result %}
  <div class="card">
    <div>{{ result.name1 }} + {{ result.name2 }}</div>
    <div class="score">{{ result.score }}%</div>
  </div>
  {% endif %}

  <h2>Saved Results</h2>
  <ul>
    {% for item in history %}
      <li><strong>{{ item.score }}%</strong> — {{ item.name1 }} &amp; {{ item.name2 }}</li>
    {% else %}
      <li>No calculations saved yet.</li>
    {% endfor %}
  </ul>
</body>
</html>
"""

def calculate_score(name1: str, name2: str) -> int:
    pair = "||".join(sorted([name1.strip().lower(), name2.strip().lower()]))
    digest = hashlib.sha256(pair.encode("utf-8")).hexdigest()
    return int(digest[:4], 16) % 101

def load_history() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

def save_entry(entry: dict) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    history = load_history()
    history.insert(0, entry)
    DATA_FILE.write_text(json.dumps(history[:50], indent=2), encoding="utf-8")

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        name1 = request.form.get("name1", "").strip()
        name2 = request.form.get("name2", "").strip()
        if name1 and name2:
            result = {
                "name1": name1,
                "name2": name2,
                "score": calculate_score(name1, name2),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            save_entry(result)
    return render_template_string(HTML, result=result, history=load_history())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
