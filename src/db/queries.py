import sqlite3
from typing import Any, Dict, List


def get_all_jobs(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    """Retrieve all jobs from the jobs table."""
    cur = conn.execute("SELECT * FROM jobs")
    columns = [description[0] for description in cur.description]
    rows = cur.fetchall()
    return [dict(zip(columns, row)) for row in rows]


def get_all_skills(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    """Retrieve all skills from the skills table."""
    cur = conn.execute("SELECT * FROM skills")
    columns = [description[0] for description in cur.description]
    rows = cur.fetchall()
    return [dict(zip(columns, row)) for row in rows]


def get_skills_by_job(conn: sqlite3.Connection, job_id: int) -> List[Dict[str, Any]]:
    """Retrieve all skills for a specific job."""
    cur = conn.execute("SELECT * FROM skills WHERE job_id = ?", (job_id,))
    columns = [description[0] for description in cur.description]
    rows = cur.fetchall()
    return [dict(zip(columns, row)) for row in rows]


def get_job_with_skills(conn: sqlite3.Connection, job_id: int) -> Dict[str, Any]:
    """Retrieve a job with all its associated skills."""
    job_cur = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    job_cols = [description[0] for description in job_cur.description]
    job_row = job_cur.fetchone()

    if not job_row:
        return None

    job_dict = dict(zip(job_cols, job_row))
    job_dict["skills"] = get_skills_by_job(conn, job_id)
    return job_dict


def get_table_stats(conn: sqlite3.Connection) -> Dict[str, int]:
    """Get row count for each table."""
    stats = {}

    jobs_cur = conn.execute("SELECT COUNT(*) FROM jobs")
    stats["jobs_count"] = jobs_cur.fetchone()[0]

    skills_cur = conn.execute("SELECT COUNT(*) FROM skills")
    stats["skills_count"] = skills_cur.fetchone()[0]

    return stats


def get_skills_summary(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    """Get a summary of skills by category."""
    cur = conn.execute(
        "SELECT category, skill, COUNT(*) as count FROM skills GROUP BY category, skill ORDER BY category, count DESC"
    )
    columns = [description[0] for description in cur.description]
    rows = cur.fetchall()
    return [dict(zip(columns, row)) for row in rows]
