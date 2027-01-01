# BriefReady AI — Structured evaluation
See [the completed evaluation report](docs/BriefReady-Evaluation-Report.pdf) and [case notes](docs/BriefReady-Evaluation-Report.md) for actual results.

15 synthetic, nonconfidential client requests and expected status cues are in evaluation_cases.json. These fixtures are not survey results. A live run uses your own private Gemini key locally. Two model calls (plus possible retry) are made per case. Check your available quota first.

Recommended first batch (stop the running local server first if you want to avoid concurrent quota use):
    & ".\.venv\Scripts\python.exe" evaluate_live.py --start 1 --count 3 --yes

Run remaining batches only if quota and time permit:
    & ".\.venv\Scripts\python.exe" evaluate_live.py --start 4 --count 4 --yes
    & ".\.venv\Scripts\python.exe" evaluate_live.py --start 8 --count 4 --yes
    & ".\.venv\Scripts\python.exe" evaluate_live.py --start 12 --count 4 --yes

Outputs under evaluation_results/ are local, ignored by Git. Do not publish anything confidential. Review JSON and CSV before reporting results.

## Measure and report
- Exact quote coverage: confirmed rows with exact source ID and literal matching quote / all confirmed rows. Zero confirmed rows are N/A, not 100%.
- Cue hits: automated keyword/status heuristics, NOT semantic correctness. A cue miss may be a synonym or a real detection error. Review every case manually.
- Manual correctness: inspect actual requirements against source; mark expected decisions detected correctly, missed, incorrectly classified, duplicate, or unsupported. Record which case and quote are involved.
- Runtime: record elapsed seconds for each completed case, compare with the original proposal's under-one-minute goal; do not claim performance that has not been measured.
- Test user feedback: ask consenting freelancers/designers to complete a request, inspect proof, answer a clarification and export a brief. Record anonymous feedback and actual outcomes; don't invent participants or ratings.
- Final presentation: distinguish completed live runs, mocked integration tests and untested scenarios; report AI assistance and known limitations.
