import sqlite3
from contextlib import closing

DB_PATH = "migrationguard.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY,
    file_name TEXT NOT NULL,
    scanned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS findings (
    id INTEGER PRIMARY KEY,
    scan_id INTEGER NOT NULL REFERENCES scans(id),
    rule_name TEXT NOT NULL,
    severity TEXT NOT NULL,
    statement TEXT NOT NULL
);
"""


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def save_scan(file_name, findings):
    status = "FAILED" if findings else "PASSED"
    with closing(connect()) as conn, conn:  # commit, then close
        cur = conn.execute(
            "INSERT INTO scans (file_name, status) VALUES (?, ?)",
            (file_name, status),
        )
        conn.executemany(
            "INSERT INTO findings (scan_id, rule_name, severity, statement) "
            "VALUES (?, ?, ?, ?)",
            [(cur.lastrowid, *finding) for finding in findings],
        )


def rule_summary():
    with closing(connect()) as conn:
        return conn.execute("""
            SELECT f.rule_name, COUNT(*) AS total,
                   COUNT(DISTINCT s.file_name) AS files
            FROM findings f
            JOIN scans s ON s.id = f.scan_id
            GROUP BY f.rule_name
            ORDER BY total DESC
        """).fetchall()

def recent_scans():
    with closing(connect()) as conn:
        return conn.execute("""
            SELECT s.scanned_at, s.status, COUNT(f.id)
            FROM scans s
            LEFT JOIN findings f ON f.scan_id = s.id
            GROUP BY s.id
            ORDER BY s.id DESC
            LIMIT 10
        """).fetchall()