import os
import sqlite3

import yaml

from src.agents.extractor import extract_batch_job_infos
from src.db.client import init_db, save_job
from src.db.queries import get_all_jobs, get_skills_summary, get_table_stats, url_exists


def load_job_descriptions():
    FOLDER = "raw_data/"
    # list all yaml files in the folder
    files = [f for f in os.listdir(FOLDER) if f.endswith(".yaml")]
    job_descriptions: list[dict] = []
    for file in files:
        with open(os.path.join(FOLDER, file), "r") as f:
            data = yaml.safe_load(f)
            job_descriptions.append(
                {"description": data["description"], "url": data.get("url")}
            )
    return job_descriptions


def main():
    db = sqlite3.connect("jobs.db")
    init_db(db)

    job_data_list = load_job_descriptions()
    print(f"Loaded {len(job_data_list)} job descriptions")

    if not job_data_list:
        print("No job descriptions found in raw_data folder")
        return

    # Filter out jobs that already exist in the database
    new_jobs = [job for job in job_data_list if not url_exists(db, job.get("url"))]

    if not new_jobs:
        print("All jobs already exist in the database")
        return

    print(
        f"Processing {len(new_jobs)} new job(s) (skipped {len(job_data_list) - len(new_jobs)} existing)"
    )

    # Extract job specs using batch processing for new jobs only
    job_descriptions = [job["description"] for job in new_jobs]
    job_specs = extract_batch_job_infos(job_descriptions)

    # Save all new results to database
    for job_spec, job_data in zip(job_specs, new_jobs):
        save_job(
            db,
            title=job_spec.title,
            company=job_spec.company,
            raw_text=job_data["description"],
            skills=job_spec.model_dump(exclude={"url", "title", "company"}),
        )

    print("\n=== Database Statistics ===")
    print(get_table_stats(db))

    print("\n=== All Jobs ===")
    for job in get_all_jobs(db):
        print(f"  - {job['title']} at {job['company']}")

    print("\n=== Skills Summary ===")
    for skill_summary in get_skills_summary(db):
        print(
            f"  {skill_summary['category']:20} | {skill_summary['skill']:30} | Count: {skill_summary['count']}"
        )

    db.close()


if __name__ == "__main__":
    main()
