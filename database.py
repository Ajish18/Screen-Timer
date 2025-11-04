# database.py
import sqlite3

DB_NAME = "usage.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS usage_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            app_name TEXT,
            duration INTEGER DEFAULT 0,
            usage_date TEXT DEFAULT (date('now')),
            UNIQUE(app_name, usage_date)
        )
    """)
    conn.commit()
    conn.close()

def log_usage(app_name, duration):
    """
    Add `duration` seconds to today's total for app_name.
    Uses ON CONFLICT to update existing row (single row per app per day).
    """
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO usage_log (app_name, duration, usage_date)
        VALUES (?, ?, date('now'))
        ON CONFLICT(app_name, usage_date)
        DO UPDATE SET duration = duration + excluded.duration
    """, (app_name, duration))
    conn.commit()
    conn.close()

def clear_old_data():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM usage_log WHERE usage_date < date('now')")
    conn.commit()
    conn.close()

def get_daily_usage_raw():
    """
    Return list of (app_name, duration_seconds) for today ordered by duration desc.
    """
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        SELECT app_name, duration FROM usage_log
        WHERE usage_date = date('now')
        ORDER BY duration DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows
