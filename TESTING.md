# Validation report — V3.1
Verified in development environment; the actual Gemini account was not used.

- Python: 27 tests passed (21 existing engine/refinement tests plus 6 API tests). Includes mock Gemini structured calls, invalid proof, conflict downgrade, revision preservation, missing key, safe errors, state reset, server guided demo, static files, API PDF bytes.
- React: 7 tests passed (sample data, quotation matching, unresolved item retention and brief generation).
- Vite optimized build passed.
- Headless Chromium 1440×900: integrated FastAPI app with simulated provider: correct real-request routing, unsupported evidence rejected, original source highlighted, arbitrary reply applied, M2 quote highlighted, branded PDF downloaded, TXT downloaded, manually edited draft persisted on navigation, offline guided demo and sample clarification, zero captured JavaScript errors.
- Mobile 390×844 browser check: evidence width and responsive navigation passed.
- Visually inspected landing page, live evidence workspace and rendered PDF first page with the approved logo. PDF sample was one page, with source IDs and no overlap.
- Previous V2.1 on user's Windows: user reported 24 tests passed, live analysis and clarification worked. This is separate from V3.1 testing.

Outstanding: actual Gemini request with user's private key/model, Windows SETUP.bat execution, public hosting, exhaustive accessibility, non-Latin PDF fonts and long/complex input testing. The simulated provider is a test fixture only and is not used by the application in normal execution. No claims of guaranteed correctness or zero hallucinations.

## V3.2 refinement verification
- 32 Python tests passed in development, including five new tests for explicit palette reply, vague delivery/simple scope, duplicate heuristic suppression, 15 evaluation fixture validity, and conflict cue matching.
- 7 frontend fixture tests passed; build succeeded.
- Re-ran integrated Chromium browser smoke test with mock provider including revision dashboard, live API flow, no-proof case, M2 reply, PDF and TXT, offline demo and mobile navigation.
- Checked rendered PDF using the user-provided synthetic restaurant brief text: one page.
- Prior V3.1 was verified on Windows by the participant, including 27 tests passed, live restaurant analysis, multiple real reanalyses and PDF export. V3.2 Windows and live evaluation are not yet verified. The 15-case evaluation is a prepared benchmark; do not report cue hits, performance, user feedback, or semantic accuracy before actual runs.
- Heuristics can reduce repeated questions but cannot prove semantic interpretation. They do not mark a requirement as confirmed based solely on a keyword.
