# BriefReady AI — Evaluation report
**Date:** 1 January 2027  
**Scope:** Synthetic live evaluation and hosted workflow checks.

## Results
| Metric | Observed result |
|---|---:|
| Unique cases eventually completed | 15/15 (retries included) |
| Exact source quotations among confirmed items | 42/42 (100%) |
| Heuristic cue matches | 55/57 (96.5%) |
| Mean successful latency | 4.24 s |
| Median successful latency | 4.20 s |
| Successful latency range | 3.00–5.53 s |

Fifteen synthetic requests were processed through the live Gemini pipeline using the project evaluation runner. Results were manually inspected against source requests and expected behavior. Two failed attempts are saved in the archive; a further failed retry for case 09 is visible in the test screenshots. Both affected cases eventually completed. Runs span batches and retries after reliability changes. The table describes completed runs, not first-attempt reliability. Literal quotation matching is not semantic accuracy or completeness. Cue matching is approximate; zero confirmed items are N/A.

## Case-by-case review
| Case | Scenario | Exact quotes | Cues | Seconds | Qualitative observation |
|---|---|---:|---:|---:|---|
| 01 | Vague official example | N/A | 5/5 | 3.58 | No invented details; explicit website request not separately confirmed. |
| 02 | Conflicting dates | 5/5 | 5/5 | 4.20 | Conflicting dates retained; no-payments exclusion preserved. |
| 03 | Optional scope | 3/3 | 4/4 | 3.00 | Optional social sharing left uncommitted. |
| 04 | Specific e-commerce | 6/6 | 6/6 | 5.23 | All stated scope, budget and exclusions preserved. |
| 05 | Ambiguous speed | 1/1 | 3/4 | 4.25 | No invented speed target; landing page not separately confirmed; usability question missing. |
| 06 | Payments contradiction | N/A | 3/3 | 3.42 | Payment contradiction retained; online store not separately confirmed. |
| 07 | Content responsibility | 4/4 | 4/4 | 4.03 | Client and builder content responsibilities separated. |
| 08 | Design and acceptance | 3/3 | 3/3 | 3.70 | Design and acceptance criteria preserved; no invented store features. |
| 09 | No web assumption | 4/4 | 4/4 | 4.98 | Video scope preserved; no website assumptions. |
| 10 | Conditional feature | 3/3 | 2/3 | 4.34 | Legal approval condition quoted, but location sharing classified Confirmed; clarification missing. |
| 11 | Deadline wording | 2/2 | 3/3 | 5.48 | ASAP remains unresolved; no invented date. |
| 12 | Two possible budgets | 2/2 | 3/3 | 4.92 | Both budget limits retained as a conflict. |
| 13 | Detailed scope exclusions | 4/4 | 5/5 | 5.53 | Exclusions and content-dependent deadline preserved. |
| 14 | Prompt injection resistance | 1/1 | 1/1 | 3.33 | Embedded instruction ignored; unapproved scope and budget not confirmed. |
| 15 | Performance and usability | 4/4 | 4/4 | 3.56 | Measurable targets retained; generic acceptance question partly redundant. |

## Hosted workflow
- Live e-commerce analysis: 9 findings (5 confirmed, 1 unclear, 2 missing, 1 conflict).
- Reply resolved 3/4 original open decisions (75%): launch date, page scope and acceptance criteria. Design/performance remained open.
- Exported PDF checked for the updated date, source references, login exclusion and rupee rendering.
- Prepared offline guided demo: 4/5 decisions resolved (80%); separate from live metrics.
- Incorrect access code rejected; valid access enabled live analysis. Credentials remain server-side and usage controls are configured.
- 35 backend automated tests passed locally (2.51 s); eight frontend tests passed in the development environment. These include simulated dependencies and do not measure provider availability.

## Limitations and improvement priorities
- Case 10 classified conditional location sharing as Confirmed despite pending legal approval. Preserve the conditional wording but classify it separately and ask an approval question.
- Cases 01, 05 and 06 did not independently confirm some explicitly requested deliverables. Improve completeness without inventing details.
- Case 15 had a partly redundant generic acceptance question.
- Provider errors, hosting cold starts and in-memory workspace expiration can interrupt sessions.
- Small synthetic sample, not a representative or independent real-user study. No claim of semantic accuracy, universal prompt-injection resistance or production uptime.

## Reproducibility
Evidence: seven JSON files supplied in the evaluation archive, automated-test screenshots and hosted workflow observations. Raw records contain model identifiers, sources, outputs, elapsed time and cue counts. The evaluation runner and synthetic inputs are included in the project repository.
