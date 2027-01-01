# BriefReady AI

**Clarity before commitment.**

BriefReady AI turns an unclear client request into an evidence-linked project brief. It follows a simple principle: **Proof or Ask**. A requirement must be grounded in the client's words, or an open decision must be surfaced for clarification.

**[Open the live application](https://briefready-ai-7u23.onrender.com/)** · **[Evaluation report (PDF)](docs/BriefReady-Evaluation-Report.pdf)** · **[Evaluation methodology](EVALUATION.md)**

## The problem

Freelancers and project teams often receive incomplete requirements, contradictory deadlines, subjective quality targets and ambiguous scope. Treating these as agreed facts leads to rework, scope creep and disputes.

BriefReady AI helps teams review the source, clarify decisions and produce a brief for human approval before committing to work.

## Try the application

### Public guided demo (no credentials required)

1. Open the application and select **Try guided demo**.
2. Review the extracted requirements and click one to inspect its source quotation.
3. Open **Clarifications** and apply the prepared client reply.
4. Observe four of five original decisions resolved (80%); the measurable performance target remains open.
5. Open **Project brief**, review or edit the draft, and export a PDF or text file.

The guided demo uses prepared sample data, not a live Gemini call.

### Protected live analysis (authorized judges)

1. Open **New request** and enter a synthetic or nonconfidential client message.
2. Enter the private judge access code provided separately by the developer.
3. Select **Analyze request** and review evidence, conflicts and missing decisions.
4. Submit a client reply in **Clarifications** and review the updated results.
5. Export the brief after human review.

The hosted service uses a free instance. The first request after inactivity may take longer to start. Live requests are limited; if the provider is unavailable, the guided demo remains available. Never enter confidential client material.

## Main capabilities

| Capability | Purpose |
|---|---|
| Requirements extraction | Identify scope, budget, timing, assets, exclusions and quality criteria. |
| Evidence inspector | Highlight the exact quotation from the original message or a later reply. |
| Conflict and gap detection | Separate confirmed, unclear, missing and conflicting requirements. |
| Prioritized clarification | Generate questions rather than invent decisions. |
| Reply reanalysis | Reassess evidence and retain unresolved decisions. |
| Resolution tracking | Measure original decisions resolved using reply evidence. |
| Project brief | Generate an editable evidence-based draft, checklist and PDF/text export. |

## How it works

```mermaid
flowchart TD
    A[Client request or reply] --> B[Gemini: Finder and Doubt Checker]
    B --> C[Gemini: Gap Checker and Question Writer]
    C --> D[Deterministic gap and quotation checks]
    D --> E[Evidence review and open decisions]
    E --> F[Client clarification]
    F --> B
    E --> G[Human review and brief export]
```

The four functional roles operate in two structured Gemini model stages, not four independent model agents. The Python validation layer checks source IDs and literal quotations, downgrades unsupported confirmed claims and preserves unresolved prior decisions. Exact quotation matching is not proof of semantic correctness, factual truth or completeness.

## Evaluation evidence

| Metric | Observed result |
|---|---:|
| Synthetic cases eventually completed | 15/15 (including retries) |
| Exact quotations among confirmed items | 42/42 |
| Heuristic cue matches | 55/57 (96.5%) |
| Mean successful analysis runtime | 4.24 seconds |
| Backend automated tests | 35 passed |
| Frontend automated tests | 8 passed |

The live hosted e-commerce walkthrough resolved 3/4 original open decisions (75%) after a sample client reply; design and performance remained open. The prepared guided demo is separate from this live result.

These are small synthetic evaluations, not real-user outcomes or a semantic accuracy score. Provider errors occurred before retries succeeded; conditional feature classification and some missed explicit requirements remain limitations. See the [full report](docs/BriefReady-Evaluation-Report.pdf), [case-by-case results](docs/BriefReady-Evaluation-Report.md) and [testing notes](TESTING.md).

## Run locally

Requires Python and pip. The included production frontend build can run without Node.js. Initial installation and live AI calls require internet access; the guided demo works without a Gemini key.

### Windows (PowerShell)

Clone or extract the source, open its root in VS Code and run:

```powershell
.\SETUP.bat
.\START.bat
```

Open http://127.0.0.1:8000/. Keep the terminal running. To configure live AI locally, copy `.env.example` to `.env` if one does not already exist and add your own Gemini API key privately. Never commit the `.env` file. The setup script can also reuse an existing private local configuration when present.

### Manual setup (macOS/Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn server:app --host 127.0.0.1 --port 8000
```

### Developer checks

Run backend tests on Windows with `.\RUN_TESTS.bat`, or run `python -m pytest -q` inside the configured virtual environment. For frontend development, install Node.js and run:

```bash
cd frontend
npm ci
npm test
npm run build
```

The tests use fixtures and mocked dependencies; live evaluation is separately opt-in and consumes provider quota.

## Project structure

| Path | Responsibility |
|---|---|
| `server.py` | FastAPI endpoints, session state, access controls and diagnostics |
| `agents.py` | Structured Gemini extraction and independent review stages |
| `proof_checker.py` | Deterministic evidence checking and revision tracking |
| `gap_guard.py` | Conservative gap and ambiguity heuristics |
| `brief_builder.py` | Brief, clarification questions, checklist and PDF export |
| `frontend/src/` | React user interface and API adapter |
| `frontend/dist/` | Bundled frontend |
| `tests/`, `frontend/tests/` | Automated tests |
| `evaluate_live.py`, `evaluation_cases.json` | Synthetic live evaluation runner and fixtures |
| `docs/` | Evaluation report |

**Technology:** React, Vite, FastAPI, Uvicorn, Python, Pydantic, Google Gen AI SDK, ReportLab, Lucide and Docker. Hosting: Render. See [hosted operation notes](HOSTED-LIVE.md).

## Privacy, reliability and limitations

- Live requests send client text to Gemini. Credentials stay on the server.
- The protected live demo uses a shared private access code, process-local rate limits and concurrency controls, not a production account system.
- Sessions are held in memory. Reloading, expiry or hosting restart may lose the workspace. Export before leaving.
- Live AI can return inconsistent classifications and may miss details. The evidence gate reduces unsupported confirmations, but cannot guarantee semantic correctness.
- Provider errors and free-instance cold starts can interrupt requests. No synthetic result is substituted for a failed live analysis.
- Human review is required before approving the brief; manual edits are not automatically evidence-verified.

## Project authorship and AI assistance

**Participant:** Yoga Prabu (solo).

ChatGPT assisted with implementation, technical testing, branding and documentation; Claude assistance was disclosed in the initial proposal. The participant performed Windows installation, live Gemini interaction, output review, evaluation runs, GitHub upload and deployment. No fabricated user feedback or independent accuracy claims are included.
