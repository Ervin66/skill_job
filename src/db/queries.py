import sqlite3
from typing import Any, Dict, List

import pandas as pd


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


def url_exists(conn: sqlite3.Connection, url: str) -> bool:
    """Check if a job with the given URL already exists in the database."""
    cur = conn.execute("SELECT COUNT(*) FROM jobs WHERE url = ?", (url,))
    count = cur.fetchone()[0]
    return count > 0


def get_total_jobs(conn: sqlite3.Connection) -> pd.DataFrame:
    """Get total number of jobs in the database as a DataFrame."""
    cur = conn.execute("SELECT COUNT(*) as total FROM jobs")
    columns = [description[0] for description in cur.description]
    rows = cur.fetchall()
    return pd.DataFrame(rows, columns=columns)


def get_unique_skills_count(conn: sqlite3.Connection) -> pd.DataFrame:
    """Get count of unique skills as a DataFrame."""
    cur = conn.execute("SELECT COUNT(DISTINCT skill) as unique_skills FROM skills")
    columns = [description[0] for description in cur.description]
    rows = cur.fetchall()
    return pd.DataFrame(rows, columns=columns)


def get_most_wanted_skill(conn: sqlite3.Connection) -> pd.DataFrame:
    """Get the most frequently appearing skill as a DataFrame."""
    cur = conn.execute(
        "SELECT skill, category, COUNT(*) as count FROM skills GROUP BY skill ORDER BY count DESC LIMIT 1"
    )
    columns = [description[0] for description in cur.description]
    rows = cur.fetchall()
    if not rows:
        return pd.DataFrame([["N/A", "N/A", 0]], columns=["skill", "category", "count"])
    return pd.DataFrame(rows, columns=columns)


def get_top_skills_by_category(
    conn: sqlite3.Connection, category: str, limit: int = 10
) -> pd.DataFrame:
    """Get top N skills for a specific category as a DataFrame.

    Args:
        conn: Database connection
        category: Skill category (e.g., 'hard_skills', 'tools', 'soft_skills')
        limit: Maximum number of skills to return (default: 10)

    Returns:
        DataFrame with 'skill' and 'count' columns
    """
    cur = conn.execute(
        "SELECT skill, COUNT(*) as count FROM skills WHERE category = ? GROUP BY skill ORDER BY count DESC LIMIT ?",
        (category, limit),
    )
    columns = [description[0] for description in cur.description]
    rows = cur.fetchall()
    return pd.DataFrame(rows, columns=columns)
