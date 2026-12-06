import os
import sqlite3
import time
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at      REAL NOT NULL,
    true_label      TEXT NOT NULL,
    predicted_label TEXT NOT NULL,
    confidence      REAL NOT NULL,
    is_anomaly      INTEGER NOT NULL,
    anomaly_score   REAL NOT NULL,
    mean_voltage    REAL NOT NULL,
    std_voltage     REAL NOT NULL,
    mean_rt_us      REAL NOT NULL,
    std_rt_us       REAL NOT NULL,
    success_rate    REAL NOT NULL
)
"""


def init_db(path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with closing(sqlite3.connect(path)) as conn:
        conn.execute(SCHEMA)
        conn.commit()


def insert_session(path, features, detection, true_label):
    """Store one analysed session and return its new id."""
    with closing(sqlite3.connect(path)) as conn:
        cur = conn.execute(
            """INSERT INTO sessions
               (created_at, true_label, predicted_label, confidence, is_anomaly,
                anomaly_score, mean_voltage, std_voltage, mean_rt_us, std_rt_us,
                success_rate)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (time.time(), true_label, detection["predicted_label"],
             detection["confidence"], int(detection["is_anomaly"]),
             detection["anomaly_score"], features["mean_voltage"],
             features["std_voltage"], features["mean_rt_us"],
             features["std_rt_us"], features["success_rate"]),
        )
        conn.commit()
        return cur.lastrowid


def list_sessions(path, limit=50):
    """Most recent sessions first."""
    with closing(sqlite3.connect(path)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM sessions ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]


def stats_by_label(path):
    """Per true scenario: how many sessions, and how many raised an alert.

    A session raises an alert if the anomaly detector flags it OR the
    classifier names it as something other than 'normal'.
    """
    with closing(sqlite3.connect(path)) as conn:
        rows = conn.execute(
            """SELECT true_label, COUNT(*),
                      SUM(CASE WHEN is_anomaly = 1 OR predicted_label != 'normal'
                               THEN 1 ELSE 0 END)
               FROM sessions GROUP BY true_label"""
        ).fetchall()
        return {label: {"sessions": n, "flagged": int(flagged or 0)}
                for label, n, flagged in rows}