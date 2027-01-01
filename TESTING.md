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
