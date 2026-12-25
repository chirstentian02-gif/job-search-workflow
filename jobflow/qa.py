"""Step 6. Catch the mistakes that get an application rejected."""
import re
import unicodedata

from pypdf import PdfReader

NUMBER = re.compile(r"\d[\d,]*\.?\d*%?")
PLACEHOLDER = re.compile(r"\[[^\]\n]{1,40}\]|\bTODO\b|\bTBD\b|\bXXX\b|lorem ipsum", re.I)


def flat(value):
    if isinstance(value, dict):
        return " ".join(flat(v) for v in value.values())
    if isinstance(value, (list, tuple)):
        return " ".join(flat(v) for v in value)
    return str(value)


def numbers(text):
    return {n.rstrip(".,") for n in NUMBER.findall(text)}


def check(pdf, job, profile, max_pages, other_companies=()):
    """Return a list of problems. An empty list means the file is ready for a visual check."""
    reader = PdfReader(pdf)
    text = " ".join(" ".join((p.extract_text() or "") for p in reader.pages).split())
    text = unicodedata.normalize("NFKC", text)  # PDFs can store Chinese characters as look-alike radicals
    low, problems = text.lower(), []
    if len(reader.pages) > max_pages:
        problems.append(f"{len(reader.pages)} pages, limit is {max_pages}: cut words, not font size")
    for needed in (profile["person"]["name"], profile["person"]["email"]):
        if needed.lower() not in low:
            problems.append(f"missing from the extracted text: {needed}")
    for hit in PLACEHOLDER.findall(text):
        problems.append(f"placeholder left in: {hit}")
    for claim in profile.get("never_claim", []):
        if re.search(rf"(?<!\w){re.escape(claim.lower())}(?!\w)", low):
            problems.append(f"claims something on your never_claim list: {claim}")
    own = flat([r.get("org", "") for r in profile["experience"]]).lower()
    for name in other_companies:
        if name.lower() != job["company"].lower() and name.lower() not in own and name.lower() in low:
            problems.append(f"names another employer: {name}")
    known = numbers(flat(profile)) | numbers(flat([job["title"], job["company"], job.get("location", "")]))
    body = re.sub(r"\b[A-Z][a-z]+ \d{1,2}, (?:19|20)\d{2}\b|\b(?:19|20)\d{2}\b", " ", text)  # letter date, years
    stray = sorted(n for n in numbers(body) - known if len(n) > 1)
    if stray:
        problems.append("numbers with no source in your profile: " + ", ".join(stray))
    return problems
