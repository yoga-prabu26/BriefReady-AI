# Install V3.2 update
This is an overlay for the V3.1 project only. Commit or back up your current work first. Stop the server and make sure your terminal is inside D:\BriefReady-AI-Final. Extract the archive directly into that same folder (allow replacing files). It updates the app source, prebuilt frontend, tests, docs and evaluation fixture/script; it does not replace your .env, .venv or .git. Old content-addressed frontend assets may remain unused; the new index.html points to the rebuilt assets. No additional Node or Python install is required for this update.

Run:
    .\RUN_TESTS.bat
    .\START.bat
Open http://127.0.0.1:8000 and Ctrl+F5 to refresh cached browser content.
Expected Python result: 32 passed. Then test live with an ordinary nonconfidential message, compare original/current metrics and inspect the updated PDF. Only after verifying the live result, commit changes and push. To evaluate the 15 synthetic cases see EVALUATION.md; live quota calls are optional and explicitly opt-in.
