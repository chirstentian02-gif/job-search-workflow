"""Step 3. Map each job requirement to evidence you can defend in an interview."""


def words(value):
    return {t.lower() for t in value or []}


def all_bullets(profile):
    for section in ("experience", "projects"):
        for role in profile.get(section, []):
            for bullet in role["bullets"]:
                yield role, bullet


def match(job, profile):
    """Return [(requirement, [evidence ids], [skills])]. Two empty lists mean a gap."""
    skills = [s for group in profile["skills"] for s in group["items"]]
    rows = []
    for req in job.get("requirements") or []:
        tags = words(req["tags"])
        ids = [b["id"] for _, b in all_bullets(profile) if tags & words(b["tags"])]
        rows.append((req["text"], ids, [s for s in skills if s.lower() in tags]))
    return rows


def pick(job, profile, section, per_role):
    """Choose the most relevant bullets. Roles keep their order in the profile (newest first)."""
    wanted = {t for r in job.get("requirements") or [] for t in words(r["tags"])}
    forced = set(job.get("include") or [])
    dropped = set(job.get("exclude") or [])
    result = []
    for role in profile.get(section, []):
        if role["id"] in dropped:
            continue
        pool = [(i, b) for i, b in enumerate(role["bullets"]) if b["id"] not in dropped]
        pool.sort(key=lambda x: (x[1]["id"] not in forced, -len(wanted & words(x[1]["tags"])), x[0]))
        keep = sorted(pool[:per_role], key=lambda x: x[0])
        if keep:
            result.append({**role, "bullets": [b["text"] for _, b in keep]})
    return result
