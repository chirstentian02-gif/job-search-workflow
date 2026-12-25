"""Steps 4 and 5. Fill the templates and print them to PDF with Chrome or Edge."""
import base64
import html
import mimetypes
import os
import re
import shutil
import subprocess
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

from .config import OUT, ROOT
from .match import pick

LAYOUTS = {"two_page": 2, "one_page": 1}
LABELS = {
    "en": dict(skills="Core Technical Skills", experience="Experience", education="Education",
               projects="Selected Projects", publications="Publications", activities="Activities",
               languages="Languages", profile="Profile"),
    "zh": dict(skills="专业技能", experience="工作经历", education="教育背景", projects="项目经历",
               publications="发表论文", activities="课外活动", languages="语言", profile="个人简介"),
}
TEX = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
       "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
       "–": "--", "·": r"\textperiodcentered{}"}
BROWSERS = ["google-chrome", "chromium", "chromium-browser", "microsoft-edge", "chrome", "msedge",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


def rich(text):
    """Escape HTML, then turn **key result** into the highlighted style."""
    return Markup(re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(str(text), quote=False)))


def tex(text):
    safe = "".join(TEX.get(c, c) for c in str(text))
    return re.sub(r"\*\*(.+?)\*\*", r"\\key{\1}", safe)


def find_browser():
    choices = [os.environ.get("JOBFLOW_BROWSER")] + BROWSERS
    for name in filter(None, choices):
        path = shutil.which(name) or (name if Path(name).is_file() else None)
        if path:
            return path
    return None


def to_pdf(html_path):
    pdf = html_path.with_suffix(".pdf")
    browser = find_browser()
    if not browser:
        print(f"No Chrome or Edge found. Open {html_path} and use Print > Save as PDF.")
        return None
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
           f"--print-to-pdf={pdf}", html_path.resolve().as_uri()]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        cmd.insert(1, "--no-sandbox")  # Chrome refuses to start as root without it
    pdf.unlink(missing_ok=True)
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120, check=False)
    if not pdf.exists():
        raise SystemExit("the browser did not write a PDF")
    return pdf


def environment():
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), undefined=StrictUndefined,
                      autoescape=lambda name: bool(name) and ".html" in name,
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["rich"] = rich
    return env


def tex_environment():
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), undefined=StrictUndefined,
                      block_start_string="<%", block_end_string="%>", variable_start_string="<<",
                      variable_end_string=">>", comment_start_string="<#", comment_end_string="#>",
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["tex"] = tex
    return env


def photo_uri(profile):
    path = profile["person"].get("photo")
    if not path:
        return ""
    path = ROOT / path
    kind = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def context(job, profile, layout):
    lang = job.get("language", "en")
    per_role = job.get("bullets_per_role", 5 if layout == "two_page" else 3)
    return dict(p=profile, person=profile["person"], job=job, t=LABELS[lang], lang=lang,
                headline=job.get("headline") or profile["person"]["headline"],
                summary=job.get("summary") or profile["summary"],
                experience=pick(job, profile, "experience", per_role),
                projects=pick(job, profile, "projects", 2),
                paper=profile.get("paper", "Letter"), photo=photo_uri(profile))


def file_stem(job, profile, kind):
    parts = [profile["person"]["name"], job["company"], job["title"], kind]
    return "_".join(re.sub(r"[^\w]+", "_", p).strip("_") for p in parts)


def resume(job, profile, layout="two_page", out=OUT):
    out.mkdir(parents=True, exist_ok=True)
    page = environment().get_template(f"resume_{layout}.html.j2").render(**context(job, profile, layout))
    path = out / f"{file_stem(job, profile, 'Resume')}.html"
    path.write_text(page, encoding="utf-8")
    return to_pdf(path)


def resume_tex(job, profile, out=OUT):
    out.mkdir(parents=True, exist_ok=True)
    page = tex_environment().get_template("resume.tex.j2").render(**context(job, profile, "two_page"))
    path = out / f"{file_stem(job, profile, 'Resume')}.tex"
    path.write_text(page, encoding="utf-8")
    return path


def cover(job, profile, date, out=OUT):
    if not job.get("cover"):
        raise SystemExit("add a `cover:` list of paragraphs to the job file first")
    out.mkdir(parents=True, exist_ok=True)
    page = environment().get_template("cover_letter.html.j2").render(
        **context(job, profile, "one_page"), date=date, closing=profile["cover_closing"])
    path = out / f"{file_stem(job, profile, 'Cover')}.html"
    path.write_text(page, encoding="utf-8")
    return to_pdf(path)
