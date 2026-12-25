# Job Search Workflow

A repeatable routine for finding jobs, deciding which ones deserve an application, and sending truthful,
tailored material. You keep your facts in one file, describe each job in another, and small Python commands
do the repetitive parts.

All people, companies and postings in this repository are fictional. Your own data stays in `private/`,
which git ignores.

## The steps

| Step | What happens | Command | Files |
|---|---|---|---|
| 1. Hunt | Build search links, start a job file | `hunt`, `add` | `config/sources.example.yaml` |
| 2. Requirement criteria | Decide apply, caution or skip, with reasons | `screen` | `config/criteria.example.yaml` |
| 3. Skills and evidence | Link each requirement to proof, and show the gaps | `match` | `config/profile.example.yaml` |
| 4. Resume | Pick the relevant bullets and print a PDF | `resume` | `templates/resume_*` |
| 5. Cover letter | Fill the letter template | `cover` | `templates/cover_letter.html.j2` |
| 6. Check | Pages, placeholders, wrong employer, unsupported numbers | `check` | |
| 7. Apply and log | You submit; the log prevents duplicates | `log`, `status` | `private/applications.csv` |
| 8. Follow up and interview | Messages and interview notes | | `templates/messages/`, `templates/interview_prep.md` |
| 9. Privacy | Look for personal data before you publish | `scan` | `private/denylist.txt` |

The reasoning behind each step is in [docs/WORKFLOW.md](docs/WORKFLOW.md).

## Quick start

You need Python 3.10 or newer, and Chrome or Edge for the PDFs.

```bash
pip install -r requirements.txt

# Try it with the fictional sample
python -m jobflow --demo run examples/jobs/apply_process_engineer.yaml
python -m jobflow --demo run examples/jobs/skip_senior_role.yaml

# Set up your own copy, then edit the files in private/
python -m jobflow init
```

The finished files are in `private/out/`.

## Daily routine

```bash
python -m jobflow hunt                               # open the links in your browser
python -m jobflow add "Company" "Job Title"          # creates private/jobs/company_job_title.yaml
#   paste the posting and list its 3 to 6 key requirements
python -m jobflow run company_job_title              # screen, match, resume, cover letter, check
#   look at every page, then submit the application yourself
python -m jobflow log company_job_title submitted_verified --evidence "Application submitted"
python -m jobflow status
```

`run` stops at a skip and tells you why.

## Resume layouts

| Layout | Command | Good for |
|---|---|---|
| Two-page, blue headings | `resume JOB` | most applications |
| One-page, centred header | `resume JOB --layout one_page` | postings that ask for one page |
| LaTeX | `resume JOB --tex` | editing in Overleaf (pdfLaTeX, Latin alphabet) |

Set `paper: A4` or `paper: Letter` in your profile. For Chinese section headings, put `language: zh` in the
job file, and point `profile:` at a second profile written in Chinese.

If Chrome or Edge is not found, set `JOBFLOW_BROWSER` to its full path, or print the HTML file to PDF.

## Using it with an AI assistant

Point the assistant at [AGENTS.md](AGENTS.md). It covers what the assistant may write, what it must ask
you, and where it has to stop.

## Before you publish a fork

```bash
git config core.hooksPath hooks       # scan before every commit
chmod +x hooks/pre-commit             # macOS and Linux only
python -m jobflow scan
```

Add your name, street, school and employers to `private/denylist.txt` so the scan can look for them. The
scan is a safety net, not a guarantee: it cannot read images or PDFs, and it does not check old commits.

## Tests

```bash
pip install pytest
python -m pytest
```

## License

[MIT](LICENSE)
