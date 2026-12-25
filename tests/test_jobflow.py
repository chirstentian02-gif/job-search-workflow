import pytest

from jobflow import config, hunt, match, privacy, qa, render, screen, track

PROFILE = config.load("profile", demo=True)
CRITERIA = config.load("criteria", demo=True)
EXAMPLES = config.ROOT / "examples" / "jobs"


@pytest.fixture
def good():
    return config.load_job(EXAMPLES / "apply_process_engineer.yaml")


@pytest.fixture
def bad():
    return config.load_job(EXAMPLES / "skip_senior_role.yaml")


def test_hunt_builds_one_link_per_combination():
    s = config.load("sources", demo=True)
    urls = [u for *_, u in hunt.links(s)]
    assert len(urls) == len(s["sites"]) * len(s["queries"]) * len(s["locations"])
    assert "f_TPR=r604800" in urls[0] and "{" not in "".join(urls)


def test_screen_decisions(good, bad):
    assert screen.screen(good, CRITERIA)[0] == "apply"
    decision, reasons = screen.screen(bad, CRITERIA)
    text = " ".join(reasons)
    assert decision == "skip"
    for part in ("47,840", "7 years", "Millwright", "own vehicle"):
        assert part in text


def test_screen_cautions(good):
    good.update(pay={}, years_required=None, description="At least 5 years of experience")
    decision, reasons = screen.screen(good, CRITERIA)
    assert decision == "caution" and any("5 years" in r for r in reasons)


def test_location_matches_whole_words(good):
    good["location"] = "London, UK"
    assert screen.screen(good, CRITERIA)[0] == "caution"


def test_match_finds_evidence_and_gaps(good):
    rows = {text: (ids, skills) for text, ids, skills in match.match(good, PROFILE)}
    assert "r-python" in rows["Analyse operating data"][0]
    assert rows["Exposure to PLC systems"] == ([], [])


def test_pick_keeps_role_order_and_honours_overrides(good):
    good.update(include=["r-lab"], exclude=["ta"])
    roles = match.pick(good, PROFILE, "experience", 2)
    assert [r["id"] for r in roles] == ["research", "coop"]
    assert any("400+" in b for b in roles[0]["bullets"])


def test_text_is_escaped():
    assert render.rich("a < b & **22%**") == "a &lt; b &amp; <b>22%</b>"
    assert render.tex("P&ID **22%** #1") == r"P\&ID \key{22\%} \#1"


def test_log_detects_duplicates_and_needs_evidence(good, tmp_path):
    log = tmp_path / "log.csv"
    assert track.find(good, log) is None
    with pytest.raises(SystemExit):
        track.add(good, "submitted_verified", "2030-01-01", path=log)
    track.add(good, "prepared", "2030-01-01", path=log)
    track.add(good, "submitted_verified", "2030-01-02", "Application submitted", path=log)
    again = track.find({**good, "job_id": ""}, log)
    assert again["status"] == "submitted_verified"
    assert screen.screen(good, CRITERIA, again)[0] == "skip"
    assert track.summary(log)[0] == {"submitted_verified": 1}


def test_scan_finds_personal_data(tmp_path):
    f = tmp_path / "notes.md"
    f.write_text("\n".join(["jane" + "@" + "realmail.net", "+1 (416) 867" + "-5309", "linkedin.com/in/" + "jane-real",
                            "C:" + "\\Users\\" + "jane", "Secret School"]), encoding="utf-8")
    found = " ".join(privacy.scan([f], ["secret school"]))
    for kind in ("email", "phone", "LinkedIn", "home folder", "denylist"):
        assert kind in found
    f.write_text("alex@example.com (000) 555-0100 linkedin.com/in/example", encoding="utf-8")
    assert privacy.scan([f], []) == []


def test_public_files_are_clean():
    assert [x for x in privacy.scan() if ".pdf" not in x] == []


@pytest.mark.skipif(not render.find_browser(), reason="needs Chrome or Edge")
@pytest.mark.parametrize("layout", render.LAYOUTS)
def test_pdf_passes_its_own_check(good, tmp_path, layout):
    pdf = render.resume(good, PROFILE, layout, tmp_path)
    assert qa.check(pdf, good, PROFILE, render.LAYOUTS[layout]) == []


@pytest.mark.skipif(not render.find_browser(), reason="needs Chrome or Edge")
def test_check_catches_mistakes(good, tmp_path):
    letter = render.cover(good, PROFILE, "January 12, 2030", tmp_path)
    assert qa.check(letter, good, PROFILE, 1) == []
    good["cover"] = ["I raised output by 87% at Wrong Company with [tool] and hold a P.Eng. licence."]
    letter = render.cover(good, PROFILE, "January 12, 2030", tmp_path)
    text = " ".join(qa.check(letter, good, PROFILE, 1, ["Wrong Company"]))
    for part in ("87%", "Wrong Company", "[tool]", "P.Eng."):
        assert part in text
