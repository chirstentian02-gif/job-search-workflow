"""Command line: python -m jobflow <step>"""
import argparse
import datetime as dt
import re
from pathlib import Path

from . import config, hunt, match, privacy, qa, render, screen, track

JOB_TEMPLATE = config.ROOT / "templates" / "job.yaml"


def show_screen(job, criteria):
    decision, reasons = screen.screen(job, criteria, track.find(job))
    print(f"{decision.upper()}: {job['title']} at {job['company']}")
    for r in reasons:
        print(f"  - {r}")
    return decision


def show_match(job, profile):
    for text, ids, skills in match.match(job, profile):
        print(f"[{'ok ' if ids or skills else 'GAP'}] {text}")
        if ids or skills:
            print(f"      {', '.join(ids + skills)}")


def show_check(pdf, job, profile, pages):
    others = {r["company"] for r in track.rows()} - {""}
    problems = qa.check(pdf, job, profile, pages, others)
    print(f"{'CHECK FAILED' if problems else 'ok'}: {Path(pdf).name}")
    for p in problems:
        print(f"  - {p}")
    return not problems


def main(argv=None):
    ap = argparse.ArgumentParser(prog="jobflow", description=__doc__)
    ap.add_argument("--demo", action="store_true", help="use the fictional example data")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create your private folder")
    sub.add_parser("hunt", help="step 1: print search links")
    p = sub.add_parser("add", help="step 1: start a job file")
    p.add_argument("company")
    p.add_argument("title")
    for name, text in (("screen", "step 2: apply, caution or skip"), ("match", "step 3: requirements vs evidence"),
                       ("resume", "step 4: build the resume"), ("cover", "step 5: build the cover letter"),
                       ("run", "steps 2 to 6 in one go")):
        p = sub.add_parser(name, help=text)
        p.add_argument("job")
        if name in ("resume", "run"):
            p.add_argument("--layout", choices=render.LAYOUTS, default="two_page")
        if name == "resume":
            p.add_argument("--tex", action="store_true", help="write LaTeX instead of a PDF")
    p = sub.add_parser("check", help="step 6: check a finished PDF")
    p.add_argument("job")
    p.add_argument("pdf")
    p.add_argument("--pages", type=int, default=2)
    p = sub.add_parser("log", help="step 7: record a result")
    p.add_argument("job")
    p.add_argument("status", choices=track.STATUSES)
    p.add_argument("--evidence", default="")
    p.add_argument("--next", default="", dest="next_action")
    sub.add_parser("status", help="step 7: totals and next actions")
    sub.add_parser("scan", help="step 9: look for personal data in public files")
    a = ap.parse_args(argv)
    today = dt.date.today()

    if a.cmd == "init":
        config.init()
    elif a.cmd == "hunt":
        for site, query, place, url in hunt.links(config.load("sources", a.demo)):
            print(f"{site} | {query} | {place}\n  {url}")
    elif a.cmd == "add":
        config.JOBS.mkdir(parents=True, exist_ok=True)
        slug = re.sub(r"[^\w]+", "_", f"{a.company}_{a.title}").strip("_").lower()
        path = config.JOBS / f"{slug}.yaml"
        if path.exists():
            raise SystemExit(f"already there: {path}")
        text = JOB_TEMPLATE.read_text(encoding="utf-8")
        path.write_text(text.replace("COMPANY", a.company).replace("TITLE", a.title), encoding="utf-8")
        print(f"created {path}\nPaste the posting into it, then: python -m jobflow run {slug}")
    elif a.cmd == "status":
        counts, todo = track.summary()
        for name, n in counts.most_common():
            print(f"{n:4}  {name}")
        for r in todo:
            print(f"next: {r['company']} | {r['title']} | {r['next_action']}")
        if not counts:
            print("The log is empty.")
    elif a.cmd == "scan":
        found = privacy.scan()
        print("\n".join(found) if found else "No personal data found in the files git would publish.")
        return 1 if found else 0
    else:
        job = config.load_job(a.job)
        if a.cmd == "log":
            track.add(job, a.status, today.isoformat(), a.evidence, a.next_action)
            print(f"logged {a.status}: {track.STATUSES[a.status]}")
            return 0
        if a.cmd == "screen":
            show_screen(job, config.load("criteria", a.demo))
            return 0
        profile = config.load(job.get("profile", "profile"), a.demo)
        date = f"{today:%B} {today.day}, {today.year}"
        if a.cmd == "match":
            show_match(job, profile)
        elif a.cmd == "check":
            return 0 if show_check(a.pdf, job, profile, a.pages) else 1
        elif a.cmd == "resume":
            print(render.resume_tex(job, profile) if a.tex else render.resume(job, profile, a.layout))
        elif a.cmd == "cover":
            print(render.cover(job, profile, date))
        elif a.cmd == "run":
            if show_screen(job, config.load("criteria", a.demo)) == "skip":
                return 0
            show_match(job, profile)
            files = [(render.resume(job, profile, a.layout), render.LAYOUTS[a.layout])]
            if job.get("cover"):
                files.append((render.cover(job, profile, date), 1))
            good = [show_check(f, job, profile, n) for f, n in files if f]
            print(f"Files are in {config.OUT}. Look at every page yourself before you send anything.")
            return 0 if all(good) else 1
    return 0
