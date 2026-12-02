import json
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).with_name("test_cases.db")

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS test_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requirement TEXT NOT NULL,
                analysis_json TEXT NOT NULL,
                test_cases_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def save_test_run(requirement, analysis, test_cases):
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO test_runs (requirement, analysis_json, test_cases_json, created_at)
               VALUES (?, ?, ?, ?)""",
            (
                requirement,
                json.dumps(analysis, ensure_ascii=False),
                json.dumps(test_cases, ensure_ascii=False),
                created_at
            )
        )
        return cursor.lastrowid

def get_history(limit=50):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, requirement, created_at FROM test_runs ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
        result = []
        for row in rows:
            result.append({
                "id": row["id"],
                "feature": row["requirement"].replace("\\n", " "),
                "created_at": row["created_at"]
            })
        return result

def get_test_run(run_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM test_runs WHERE id = ?", (run_id,)).fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "requirement": row["requirement"],
            "analysis": json.loads(row["analysis_json"]),
            "test_cases": json.loads(row["test_cases_json"]),
            "created_at": row["created_at"]
        }
