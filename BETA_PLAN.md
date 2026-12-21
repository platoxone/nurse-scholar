# NurseScholar V15 — private beta plan

Use fictional projects, synthetic datasets and dedicated test accounts only. No patient records, real student data or real charges. An authorized adult/developer manages service accounts and credentials.

## Configuration gate
Run `python preflight.py` with configuration supplied in the process environment. It checks configuration format only, not credential validity. It does not load .env automatically or contact services. Keep credentials out of source code and feedback. The AI and payment checks may remain pending for an offline-only beta. Follow DEPLOYMENT.md for private staging.

## Acceptance scenarios
| ID | Scenario | Expected result | Status |
|---|---|---|---|
| B01 | Open private staging from desktop and mobile | Reviewer gate blocks anonymous visitors; HTTPS valid | Pending |
| B02 | Register two test users, verify emails, reset password | Independent sessions and verified accounts | Pending |
| B03 | Save and restore fictional projects across devices | Each user sees only their own cloud data | Pending |
| B04 | Attempt cross-account reads and admin actions | Denied; no private data revealed | Pending |
| B05 | Search PubMed and Crossref | Results link to original records; no invented references | Pending |
| B06 | Ask AI for research guidance | Authenticated request, appropriate answer, quota enforced | Pending |
| B07 | Import synthetic dataset and run statistical tests | Compare against independent known results | Pending |
| B08 | Export Word and printable PDF | Correct content, layout and no lost data | Pending |
| B09 | Verify test payment manually through staging | Correct test entitlement; duplicate verification does not extend access | Pending |
| B10 | Delete dedicated test account | Reauthentication required; verify related data removal | Pending |
| B11 | Log out on shared browser | Verify local workspace isolation; clear test data | Pending |
| B12 | Keyboard and mobile accessibility | Controls usable, visible focus, readable contrast | Pending |

## Feedback and decision
Use BETA_FEEDBACK.csv. Record only tester aliases and synthetic scenario identifiers. Never include passwords, API keys or identifiable information. Block public release for any access-control failure, data loss, incorrect statistical result or payment safety issue. Retest fixes before approval. Public hosting and real payment activation are outside this beta release.
