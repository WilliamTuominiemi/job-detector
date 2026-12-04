import os
import uuid
import psycopg2
from difflib import SequenceMatcher

def get_connection():
    return psycopg2.connect(os.getenv("DATABASE_URL"))

def normalize_job(job: str) -> str:
    return "|".join(part.strip() for part in job.split("|"))

def normalize_link(link: str | None) -> str | None:
    if not link:
        return None
    normalized = link.strip().rstrip("/")
    return normalized or None

def get_seen_jobs() -> tuple[set[str], set[str]]:
    query = "SELECT title, company, location, link FROM seen_jobs;"
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
            seen_jobs = {
                "|".join((part or "").strip() for part in row[:3])
                for row in rows
            }
            seen_links = {
                normalized
                for row in rows
                if (normalized := normalize_link(row[3])) is not None
            }
            return seen_jobs, seen_links

def save_new_jobs(jobs):
    if not jobs:
        return

    query = """
    INSERT INTO seen_jobs (id, title, company, location, link)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (id) DO NOTHING;
    """
    records = [
        (
            uuid.uuid4().hex,
            *([part.strip() for part in job.split("|")] + ["-", "-", "-"])[:3],
            normalize_link(link),
        )
        for job, link, *_ in jobs
    ]

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(query, records)
        conn.commit()

def similar(a, b):
    return SequenceMatcher(None, a, b).ratio()

def filter_out_seen_jobs(found_jobs):
    new_jobs = []
    seen_jobs, seen_links = get_seen_jobs()

    for entry in found_jobs:
        job, link = entry[0], entry[1]
        normalized_job = normalize_job(job)
        normalized_link = normalize_link(link)

        if normalized_link and normalized_link in seen_links:
            continue

        if any(similar(normalized_job, seen_job) > 0.9 for seen_job in seen_jobs):
            continue

        new_jobs.append(entry)
        seen_jobs.add(normalized_job)
        if normalized_link:
            seen_links.add(normalized_link)

    return new_jobs
