# BriefReady AI — Hosted operation

Live application: https://briefready-ai-7u23.onrender.com/

The Docker image enables hosted mode. The public guided demo is available without a key. Protected live analysis requires the following server-side secrets:

- `GEMINI_API_KEY`: private Gemini API credential.
- `BRIEFREADY_ACCESS_CODE`: random ASCII access code of at least 20 characters.

Configure them privately in the Render service Environment settings. Never include secret values in GitHub, screenshots or submission documents. Provide only the judge access code privately to authorized judges; never share the Gemini API key.

The judge access code is held in browser memory. Reloading may require re-entering it. Wrong or missing codes are rejected before upstream AI work. New live analyses and client replies share a process-local allowance of 6 requests per minute and 30 per hour, with up to three concurrent live requests. An analysis can make multiple provider calls. A restart resets the allowance. These controls are not durable quota or billing guarantees; retain provider quota controls.

The service uses one worker and memory-only workspaces, with a one-hour inactivity expiration. Hosting restarts and cold starts may interrupt sessions. Export before leaving or redeploying. Rotate the access code after judging and disable live access when no longer needed.

For a new deployment, use the repository Dockerfile, deploy the main branch, configure secrets, and verify the public demo, wrong-code rejection, valid request, live reply and export.

The application reports provider errors without exposing raw exception messages, credentials or client text in its diagnostic logging. Live input is sent to Gemini. Use nonconfidential synthetic data.
