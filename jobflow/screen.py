"""Step 2. Decide apply / caution / skip from written rules, with a reason for each."""
import re

HOURS_PER_YEAR = 2080
YEARS = re.compile(r"(\d{1,2})\s*(?:\+|plus)?\s*(?:-|–|to)?\s*(?:\d{1,2})?\s*\+?\s*years?", re.I)


def annual_pay(job):
    """Top of the posted range per year, or None when no pay is posted."""
    pay = job.get("pay") or {}
    top = pay.get("max") or pay.get("min")
    if not top:
        return None
    return top * {"year": 1, "month": 12, "hour": HOURS_PER_YEAR}[pay.get("period", "year")]


def years_in_text(text):
    found = [int(m.group(1)) for m in YEARS.finditer(text or "")]
    return max(found) if found else 0


def screen(job, criteria, previous=None):
    """Return (decision, reasons). `previous` is an earlier log entry for the same job."""
    skip, caution, ok = [], [], []
    if previous:
        skip.append(f"already in the log as '{previous['status']}' ({previous['date']})")

    pay, floor = annual_pay(job), criteria.get("min_annual_pay", 0)
    if pay is None:
        caution.append("no pay posted")
    elif pay < floor:
        skip.append(f"pay tops out at {pay:,.0f}, below the {floor:,.0f} floor")
    else:
        ok.append("pay meets the floor")

    limit = criteria.get("max_years_required", 99)
    if job.get("years_required") is not None:
        years = job["years_required"]
        (skip if years > limit else ok).append(f"asks for {years} years of experience (limit {limit})")
    else:
        years = years_in_text(job.get("description"))
        if years > limit:
            caution.append(f"text mentions {years} years; read it and set years_required")

    held = {c.lower() for c in criteria.get("credentials_held", [])}
    for need in job.get("must_have_credentials") or []:
        if need.lower() not in held:
            skip.append(f"needs a credential you do not hold: {need}")

    text = f"{job.get('title', '')}\n{job.get('description', '')}".lower()
    for phrase in criteria.get("skip_phrases", []):
        if phrase.lower() in text:
            skip.append(f"contains skip phrase: {phrase}")
    for phrase in criteria.get("caution_phrases", []):
        if phrase.lower() in text:
            caution.append(f"contains caution phrase: {phrase}")

    places, where = criteria.get("locations", []), job.get("location") or ""
    # Whole words only, so ON does not match London
    if places and not any(re.search(rf"(?<!\w){re.escape(p)}(?!\w)", where, re.I) for p in places):
        caution.append(f"location outside your list: {job.get('location') or 'not stated'}")

    decision = "skip" if skip else "caution" if caution else "apply"
    return decision, skip + caution + ok
