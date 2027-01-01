# BriefReady AI — Final integration (V3.1)
Evidence-first client requirements analysis: Proof or Ask. React/Vite frontend, FastAPI bridge, Python/Pydantic analysis engine, Gemini, deterministic quotation validation, client clarification, professional PDF and offline demo. This package includes editable frontend source and its optimized build. The approved logo is included unchanged as the generated PNG and displayed in the browser, favicon and PDF.

## Windows installation (recommended)
Extract the ZIP to D:\BriefReady-AI-Final (not into the earlier projects). The folder should directly contain server.py, SETUP.bat, START.bat, requirements.txt and frontend.
In VS Code, File > Open Folder, choose D:\BriefReady-AI-Final, then Terminal > New Terminal. Run:

    cd D:\BriefReady-AI-Final
    .\SETUP.bat
    .\START.bat

Open http://127.0.0.1:8000/ (not the earlier port 5173 or 8501). Keep the terminal running; Ctrl+C stops the server. SETUP creates an isolated .venv, installs dependencies, and copies the existing D:\BriefReady-AI\.env privately only if the new folder does not already have one. It never echoes the contents. Never send, commit, or screenshot the key. If your existing .env is somewhere else, copy it to the new root privately. No Node installation is needed to run the included prebuilt frontend. Internet is needed for initial Python dependency installation and live Gemini; the guided demo and PDF generation work offline after setup.

### Manual setup alternative
    & "D:\BriefReady-AI\.venv\Scripts\python.exe" -m venv .venv
    & ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
    Copy-Item -LiteralPath "D:\BriefReady-AI\.env" -Destination ".env"
    & ".\.venv\Scripts\python.exe" -m uvicorn server:app --host 127.0.0.1 --port 8000

Do not overwrite an already configured .env unnecessarily. The default model is gemini-3.5-flash-lite; use GEMINI_MODEL in the server .env if your authorized Gemini account requires a different model. Configuration status simply checks that a key is set, not whether the key or model is valid.

## Test the application
1. Select Try guided demo from the landing page. No Gemini call occurs. Initial result: 6 confirmed, 2 unclear, 2 missing and 1 conflict.
2. Select Product catalogue and inspect the highlighted source. Filter Conflict to inspect the competing dates.
3. Open Clarifications > Load sample reply > Review reply & update. It resolves four of five original decisions; the measurable performance target stays open. Inspect the updated deadline and M2 source, then edit and download the PDF from Project brief.
4. For live verification, open New request; paste arbitrary nonconfidential client text and click Analyze request. Alternatively load one of the sample requests and analyze it live.
5. Read results, verify source quotations, provide a real client reply, inspect updated metrics/evidence and export the PDF. If live mode fails, the app displays an error rather than substituting sample results.
6. Run .\RUN_TESTS.bat for server and backend tests; no real Gemini key is needed.

## Architecture
- server.py: single-origin FastAPI, API endpoints /api/config, /api/analyze, /api/reply, /api/pdf, /api/reset, /api/demo, /api/health; static bundled UI. The interactive guided demo in the browser is prepared sample data independent of the AI server.
- agents.py: two Gemini calls (extraction and independent review) with structured output and a deterministic gate.
- proof_checker.py: exact source-ID and substring matching, downgrade unsupported confirmed claims, preserve unresolved prior decisions, check reply evidence before resolution.
- gap_guard.py: conservative website-specific missing/unclear decision heuristics.
- brief_builder.py: confirmed evidence-based brief, questions, checklist and ReportLab PDF.
- frontend/src/: React presentation, API adapter, CSS, offline fixtures.
- frontend/dist/: production frontend bundled locally, including licensed fonts.
- tests/: deterministic Python engine and API tests, mocked Gemini responses, no external provider access.

## Developer workflow
With VS Code in project root run the server on port 8000. In a second terminal:
    cd frontend
    npm ci
    npm run dev
The Vite development proxy forwards /api to the server. For final distribution:
    npm test
    npm run build
Then restart the Python server. The bundled build serves at port 8000. Do not use file:// or a static-only server for live analysis.

## Data and safety
Live analysis sends client text to Gemini. The server stores live sessions in memory, with a one-hour inactivity expiration and a concurrency/capacity limit. Refreshing the page loses the browser workspace; export first. New sample analysis or a replacement live analysis resets the prior server workspace when possible; no disk database. Live results are nondeterministic. Exact quote matching confirms source wording, not its interpretation, truth or completeness. Review with the client. PDF supports commonly used Latin text; other scripts may need suitable font configuration. Manual brief edits are not automatically verified.
Keep .env, .venv, logs and user/client data out of GitHub. The key is read only by the backend. The development/test endpoint is local and unauthenticated; do not expose a live API key to public, untrusted anonymous traffic.

## Submission / deployment
For the hackathon demo, use the tested local Windows run above and include the source repository, README, TESTING.md and a short demo video. To host privately, build the frontend, install requirements, configure GEMINI_API_KEY using the host's server-side secret environment, and run `python -m uvicorn server:app --host 0.0.0.0 --port 8000` behind an authenticated HTTPS reverse proxy or private network. Restrict ingress, quota and rate limits before any remote use. The included Dockerfile is an optional container starting point, not a verified hosted deployment. Use a single server worker because sessions are memory-only. Do not commit your secret. No deployment is performed by this package.

## V3.2 competition refinement
This update supersedes the V3.1 UI and backend files, preserving the approved branding and integration design. Added actual initial/current confirmed coverage and original-resolution counts, clearer no-open and no-match states, more conservative heuristic handling of explicit design choices and vague ASAP/simple wording, PDF hierarchy refinement, and 15 synthetic evaluation cases. See EVALUATION.md for opt-in live evaluation with your own key.
Significant AI assistance: ChatGPT assisted with source implementation, technical testing, branding generation, documentation and revisions; Round 1 proposal disclosed Claude assistance. The solo participant performed Windows installation, live Gemini interaction, output review and GitHub upload. Only eligible work during the official build window should be submitted; verify event dates and disclose reused material. Framework dependencies include React, Vite, FastAPI, Uvicorn, Pydantic, Google Gen AI SDK, python-dotenv, ReportLab, Lucide and Fontsource fonts; tests use pytest and the optional Playwright browser harness. The AI roles in the proposal are grouped into two structured model stages (not four independent agents). Human review remains required.
