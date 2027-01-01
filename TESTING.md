# BriefReady AI — Testing and validation

## Automated checks

- Backend: 35 tests passed on the participant's Windows machine (2.51 seconds).
- Frontend: 8 tests passed in the development environment.
- Development browser smoke checks used a simulated provider to exercise routing, source highlighting, unsupported evidence, reply updates, brief editing and PDF/text export.
- Automated tests use fixtures and mocked dependencies. They do not measure live provider uptime.

## Hosted walkthrough

Observed on the deployed Render application:

- Public guided demo loads without the judge access code.
- Wrong live access code rejected; correct code enabled live analysis.
- Live synthetic e-commerce request produced nine findings: five confirmed, one unclear, two missing and one conflict.
- The supplied reply resolved launch date, page scope and acceptance criteria (3 of 4 original decisions); design/performance remained open.
- Exported PDF checked for updated date, source references, login exclusion and the rupee symbol.
- Interim provider errors and workspace expiry were observed. After a fresh analysis and retry, reply reanalysis completed successfully.

## Reproduce

In the project root on Windows, run:

```powershell
.\RUN_TESTS.bat
cd frontend
npm ci
npm test
```

For a live evaluation, follow [EVALUATION.md](EVALUATION.md). Live cases require a private key and consume provider quota.

## Limitations

No measured real-user usability study or independent semantic scoring. Exact source quotations do not guarantee correct interpretation. The synthetic evaluation found a conditional feature classification issue and some under-confirmed requirements. Free hosting can sleep; workspaces and limits are process-local. Extensive accessibility, multilingual PDF rendering and production-scale reliability remain unverified.

See [evaluation report](docs/BriefReady-Evaluation-Report.pdf) for actual metrics and individual case notes.
