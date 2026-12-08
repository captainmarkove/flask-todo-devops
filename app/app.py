import os
import time

import psycopg2
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)

DB_SETTINGS = {
    "host": os.environ.get("DB_HOST", "todo-db"),
    "dbname": os.environ.get("DB_NAME", "tododb"),
    "user": os.environ.get("DB_USER", "todo"),
    "password": os.environ.get("DB_PASSWORD", "todopass"),
}

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Todo App</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 520px; margin: 40px auto; }
    h1 { color: #0A2463; }
    li { margin: 6px 0; }
  </style>
</head>
<body>
  <h1 id="heading">Todo App</h1>
  <form action="{{ url_for('add_task') }}" method="post">
    <input id="task" name="title" type="text" placeholder="New task" required>
    <button id="add-btn" type="submit">Add</button>
  </form>
  <ul id="task-list">
    {% for task in tasks %}
    <li class="task-item">
      <span class="task-title">{{ task[1] }}</span>
      <form action="{{ url_for('delete_task', task_id=task[0]) }}" method="post"
            style="display:inline">
        <button class="delete-btn" type="submit">Delete</button>
      </form>
    </li>
    {% endfor %}
  </ul>
</body>
</html>"""


def get_connection(retries=30):
    last_error = None
    for _ in range(retries):
        try:
            return psycopg2.connect(**DB_SETTINGS)
        except psycopg2.OperationalError as error:
            last_error = error
            time.sleep(1)
    raise last_error


def init_db():
    conn = get_connection()
    with conn, conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS tasks ("
            "id SERIAL PRIMARY KEY, title VARCHAR(200) NOT NULL)"
        )
    conn.close()


@app.route("/")
def index():
    conn = get_connection()
    with conn, conn.cursor() as cur:
        cur.execute("SELECT id, title FROM tasks ORDER BY id")
        tasks = cur.fetchall()
    conn.close()
    return render_template_string(PAGE, tasks=tasks)


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    if title:
        conn = get_connection()
        with conn, conn.cursor() as cur:
            cur.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
        conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    conn = get_connection()
    with conn, conn.cursor() as cur:
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    conn.close()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    conn = get_connection()
    with conn, conn.cursor() as cur:
        cur.execute("SELECT 1")
    conn.close()
    return {"status": "ok", "database": "connected"}


init_db()
