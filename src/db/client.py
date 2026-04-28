import json
import sqlite3
from datetime import date


def init_db(conn):
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            title    TEXT NOT NULL,
            company  TEXT NOT NULL,
            raw_text TEXT NOT NULL,
            added_at DATE NOT NULL,
            url      TEXT UNIQUE
        );
        CREATE TABLE IF NOT EXISTS skills (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id   INTEGER REFERENCES jobs(id),
            category TEXT NOT NULL,
            skill    TEXT NOT NULL,
            added_at DATE NOT NULL
        );
    """
    )
    conn.commit()


def save_job(conn, title, company, raw_text, skills: dict):
    today = date.today().isoformat()

    cur = conn.execute(
        "INSERT INTO jobs (title, company, raw_text, added_at, url) VALUES (?,?,?,?,?)",
        (title, company, raw_text, today, skills.get("url")),
    )
    job_id = cur.lastrowid

    rows = []
    for category, skill_list in skills.items():
        if isinstance(skill_list, list):
            for skill in skill_list:
                rows.append((job_id, category, skill, today))

    conn.executemany(
        "INSERT INTO skills (job_id, category, skill, added_at) VALUES (?,?,?,?)", rows
    )
    conn.commit()
    print(f"Saved job #{job_id} with {len(rows)} skills")
