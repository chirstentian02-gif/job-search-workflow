"""Step 9. Refuse to publish personal data."""
import re
import subprocess

from .config import PRIVATE, ROOT

RULES = {
    "email address": re.compile(r"\b[\w.+-]+@(?!example\.(?:com|org)\b|users\.noreply\.github\.com\b)[\w-]+(?:\.[\w-]+)+\b"),
    "phone number": re.compile(r"(?<![\w.])(?:\+\d{1,3}[ .-]?)?\(?\d{3}\)?[ .-](?!555[ .-]01)\d{3,4}[ .-]\d{4}(?!\w)"),
    "LinkedIn profile": re.compile(r"linkedin\.com/in/(?!example\b)[\w%-]+", re.I),
    "Canadian postal code": re.compile(r"\b[ABCEGHJ-NPRSTVXY]\d[A-Z] ?\d[A-Z]\d\b"),
    "Chinese ID number": re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)"),
    "social insurance number": re.compile(r"(?<!\d)\d{3}-\d{3}-\d{3}(?!\d)"),
    "home folder path": re.compile(r"(?:[A-Za-z]:[\\/]+Users[\\/]+|/home/|/Users/)(?!<|you\b)\w+", re.I),
    "access token": re.compile(r"\b(?:gh[pousr]_\w{20,}|github_pat_\w{20,}|sk-[\w-]{20,}|AKIA[A-Z0-9]{16})\b"),
}
BINARY = {".pdf", ".doc", ".docx", ".xlsx", ".pptx", ".png", ".jpg", ".jpeg", ".zip"}


def public_files():
    """Files git would publish. Without git, every file outside the ignored folders."""
    run = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT,
                         capture_output=True, text=True, check=False)
    if run.returncode == 0:
        return [ROOT / f for f in run.stdout.splitlines() if (ROOT / f).is_file()]
    skip = {"private", "out", ".git", ".venv", ".pytest_cache", "__pycache__"}
    return [p for p in ROOT.rglob("*") if p.is_file() and not skip & set(p.relative_to(ROOT).parts)]


def denylist():
    path = PRIVATE / "denylist.txt"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    return [w.strip().lower() for w in lines if w.strip() and not w.startswith("#")]


def scan(files=None, deny=None):
    deny = denylist() if deny is None else [w.lower() for w in deny]
    findings = []
    for path in files or public_files():
        rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        for word in deny:
            if word in str(rel).lower():
                findings.append(f"{rel}: file name contains a denylist word")
        if path.suffix.lower() in BINARY:
            findings.append(f"{rel}: binary document, check it by hand before publishing")
            continue
        for no, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            findings += [f"{rel}:{no}: {name}" for name, rule in RULES.items() if rule.search(line)]
            findings += [f"{rel}:{no}: denylist word" for word in deny if word in line.lower()]
    return findings
