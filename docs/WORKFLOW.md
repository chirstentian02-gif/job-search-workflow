# The workflow in detail

## 1. Hunt

- Search by the work you want, not only by the title. Try several titles for the same work.
- Read the whole posting. The hard requirements are often in the last paragraph.
- Prefer the employer's own page to a repost, and save the job ID.
- "Entry level" in a search filter does not mean the employer accepts new graduates.

The tool only builds links. It does not scrape sites or submit forms.

## 2. Requirement criteria

| Decision | Meaning |
|---|---|
| **Apply** | You meet the hard requirements and have real evidence for the main ones |
| **Caution** | Something needs a second look, such as missing pay or a trainable gap |
| **Skip** | A hard requirement is not met, or the job is already in your log |

Separate three kinds of requirement:

1. **Hard:** licences, legal status, a stated minimum of experience. Missing one means skip.
2. **Preferred:** apply if you can show something close.
3. **Trainable:** say honestly that you would need training.

Avoid "match percentages". A short list of reasons tells you more.

## 3. Skills and evidence

Keep every fact in `private/profile.yaml`. Each bullet has an `id`, `tags`, and a `source` that says where
the fact comes from.

- List a skill only if you could answer a question about it.
- Use the posting's own wording for a skill you truly have. That helps both people and screening software.
- `match` prints `GAP` when nothing supports a requirement. Mention it in the letter or leave it for the
  interview. Do not hide it.

## 4. Resume

A strong bullet says what you did, to what, how, and what came of it.

| Weak | Stronger |
|---|---|
| Responsible for repair data | Grouped a year of repair tickets by cause and found that worn seals explained 40% of them |
| Used Python | Wrote Python scripts that replaced about 3 hours of manual log cleaning a week |

- **Numbers need a source.** With no number, name what you delivered or found. Never estimate one to fill
  a gap.
- **Say what kind of number it is.** A simulated or predicted gain is not a measured one.
- **Show your own part.** Write "led" only if you led. "Assisted" is fine when it is followed by what you did.
- **Tools are the method, not the result.**
- **Keep jobs in date order.** Tailor by choosing bullets, not by moving jobs around.
- **Too long?** Cut general duties first, then repeated skills. Do not shrink the text.

Try to have one story behind each role that shows digging into a cause, serving someone's need, or acting
to remove a blocker.

## 5. Cover letter

Three short paragraphs and a closing:

1. The role, and why your background fits it.
2. Your best evidence for their top one or two requirements, with a result.
3. The most important gap, stated plainly, and the nearest thing you have done.

## 6. Check

`check` reports problems it can detect: too many pages, unreadable text, leftover placeholders, another
employer's name, anything on your `never_claim` list, and numbers that are not in your profile. It cannot
judge truth or layout, so open every page and read it.

## 7. Apply and log

When you fill in a form:

- Replace the resume the site remembers from last time, and check the file name.
- Correct whatever the site's resume parser guessed.
- Answer experience questions for the exact field asked about. Zero is an acceptable answer.
- Read questions about work authorization closely. "Now" and "in the future" are different questions.
- Turn off job alerts and "follow company" boxes you do not want.

| Status | Use it when |
|---|---|
| `prepared` | the material is ready, nothing was sent |
| `ready_for_user` | the form is filled, and you must sign in, pass a check or press submit |
| `submitted_verified` | the site showed a receipt, and you copied its words into `--evidence` |
| `submitted_user_reported` | you submitted it and did not keep the receipt text |
| `skipped` | screening said no; keep the reason so you do not research it again |
| `blocked` | a technical problem stopped it |
| `interview`, `rejected`, `offer` | the employer answered |

A finished PDF, a full progress bar or a click on "Submit" is not proof. Only a receipt is.

The duplicate check compares the job ID first, then company, title and location together.

## 8. Follow up and interview

Use [the message templates](../templates/messages/README.md) and
[the interview sheet](../templates/interview_prep.md). Prepare one story for each bullet on the version of
the resume you actually sent.

## 9. Privacy

- `private/` holds your profile, jobs, log and PDFs, and git ignores it.
- Never store passwords, verification codes, ID numbers or bank details in any of these files.
- Run `scan` before each push. If something private was already committed, deleting the file is not enough:
  it stays in the git history.
