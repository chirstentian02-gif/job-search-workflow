"""Step 7. One log for every application. It also powers duplicate detection."""
import csv
import re
from collections import Counter

from .config import PRIVATE

LOG = PRIVATE / "applications.csv"
FIELDS = ["date", "status", "company", "title", "location", "job_id", "url", "evidence", "next_action"]
STATUSES = {
    "prepared": "materials are ready, nothing has been sent",
    "ready_for_user": "form is filled; you must sign in, pass a check or press submit",
    "submitted_verified": "the site showed a clear receipt, quoted in `evidence`",
    "submitted_user_reported": "you submitted it yourself",
    "skipped": "rejected in screening, with the reason",
    "blocked": "a technical problem stopped it",
    "interview": "an interview is booked or done",
    "rejected": "the employer said no",
    "offer": "the employer made an offer",
}


def key(text):
    return re.sub(r"\W+", "", str(text or "").lower())


def rows(path=LOG):
    if not path.exists():
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def find(job, path=LOG):
    """Latest entry with the same job id, or the same company, title and location."""
    for row in reversed(rows(path)):
        if job.get("job_id") and key(row["job_id"]) == key(job["job_id"]):
            return row
        if all(key(row[f]) == key(job.get(f)) for f in ("company", "title", "location")):
            return row
    return None


def add(job, status, date, evidence="", next_action="", path=LOG):
    if status not in STATUSES:
        raise SystemExit(f"unknown status. Use one of: {', '.join(STATUSES)}")
    if status == "submitted_verified" and not evidence.strip():
        raise SystemExit("submitted_verified needs --evidence with the confirmation text you saw")
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with open(path, "a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
        out = csv.DictWriter(f, FIELDS)
        if new:
            out.writeheader()
        out.writerow({"date": date, "status": status, "evidence": evidence, "next_action": next_action,
                      **{k: job.get(k, "") for k in ("company", "title", "location", "job_id", "url")}})


def summary(path=LOG):
    """Count each job once, by its latest status."""
    latest = {}
    for row in rows(path):
        latest[key(row["job_id"]) or key(row["company"] + row["title"] + row["location"])] = row
    return Counter(r["status"] for r in latest.values()), [r for r in latest.values() if r["next_action"]]
