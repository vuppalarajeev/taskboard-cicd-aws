import os
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template, request


def create_app(test_config=None):
    """Test Configuration"""
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get("TASKBOARD_DATABASE", str(Path(app.instance_path) / "taskboard.db"))
    )

    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    def get_db():
        """Database"""
        db_path = app.config["DATABASE"]
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def init_db():
        """Table Creation"""
        with get_db() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    init_db()

    @app.get("/")
    def index():
        """Index"""
        return render_template("index.html")

    @app.get("/health")
    def health():
        """Health"""
        return jsonify({"status": "healthy"}), 200

    @app.get("/api/tasks")
    def list_tasks():
        """Tasks"""
        with get_db() as connection:
            rows = connection.execute(
                "SELECT id, title, description, completed, created_at "
                "FROM tasks ORDER BY id DESC"
            ).fetchall()
        return jsonify([dict(row) for row in rows])

    @app.post("/api/tasks")
    def create_task():
        """Task Creation"""
        data = request.get_json(silent=True) or {}
        title = str(data.get("title", "")).strip()
        description = str(data.get("description", "")).strip()

        if not title:
            return jsonify({"error": "Task title is required."}), 400
        if len(title) > 120:
            return jsonify({"error": "Task title must be 120 characters or fewer."}), 400
        if len(description) > 500:
            return jsonify({"error": "Description must be 500 characters or fewer."}), 400

        with get_db() as connection:
            cursor = connection.execute(
                "INSERT INTO tasks (title, description) VALUES (?, ?)",
                (title, description),
            )
            task_id = cursor.lastrowid
            row = connection.execute(
                "SELECT id, title, description, completed, created_at FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()

        return jsonify(dict(row)), 201

    @app.patch("/api/tasks/<int:task_id>")
    def update_task(task_id):
        """Task Posting"""
        data = request.get_json(silent=True) or {}
        if "completed" not in data or not isinstance(data["completed"], bool):
            return jsonify({"error": "A boolean 'completed' value is required."}), 400

        with get_db() as connection:
            cursor = connection.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?",
                (int(data["completed"]), task_id),
            )
            if cursor.rowcount == 0:
                return jsonify({"error": "Task not found."}), 404
            row = connection.execute(
                "SELECT id, title, description, completed, created_at FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()

        return jsonify(dict(row))

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id):
        """Task Deletion"""
        with get_db() as connection:
            cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cursor.rowcount == 0:
            return jsonify({"error": "Task not found."}), 404
        return jsonify({"message": "Task deleted."})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
