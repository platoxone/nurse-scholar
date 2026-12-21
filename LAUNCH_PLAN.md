# NurseScholar V16 — Launch handoff

Status: private staging candidate. Public launch is not approved. The research modules are retained from V15; this release adds operational documentation, not a new service integration.

## 1. Local demonstration
Extract the archive. From the application directory run `python server.py`, then visit http://localhost:8000. Use fictional research projects and synthetic datasets. The standalone HTML is useful for offline tools only. Run `python -m unittest discover -s tests` and optionally `python tests/check_statistics.py` (Node and SciPy required).

## 2. Private staging
An authorized adult/developer manages hosting, domain registration, billing and secrets. Follow DEPLOYMENT.md for the existing Docker/Caddy staging configuration, use a separate test Supabase database, and run preflight.py with environment variables supplied. Do not expose the development HTTP server directly. Keep password protection, noindex and test-only payments. Never send secret keys in chat or commit them to source control.

## 3. Go/no-go criteria
| Gate | Owner | Acceptance evidence |
|---|---|---|
| Hosting | Developer | HTTPS and private access verified; production server replacement reviewed |
| Authentication | Developer | Registration, recovery, account deletion and two-account isolation verified |
| Research tools | Nursing educator | Known datasets and citations checked; no invented results |
| Documents | QA reviewer | Word and printed PDF checked visually |
| AI | Developer and educator | Source accuracy, privacy, quotas and failure handling checked |
| Privacy and security | Qualified reviewer | Threat model, security review, retention and privacy terms approved |
| Accessibility | QA reviewer | Keyboard, screen reader and mobile tests passed |
| Payments | Authorized adult/operator | Test transactions only; separate commercial compliance review |
| Operations | Operator | Restore drill, incident response and support ownership demonstrated |

Any failed or untested gate blocks public launch. Record evidence in RELEASE_CHECKLIST.md and BETA_FEEDBACK.csv. Do not use identifiable patient or student records during beta.

## 4. Student onboarding and outreach
Pilot with a small invited group of nursing students and a supervising educator, with appropriate consent and institutional permission. Demonstrate topic selection, objectives, a literature search, a synthetic dataset and a document export. Ask testers to rate clarity, accuracy, mobile usability and research integrity. Obtain permission before using school names or endorsements. Publish a short tutorial and FAQ after fixes. Do not promise guaranteed grades, publication or verified AI citations.

## 5. Operations and maintenance
Before each release, back up approved data, retain the previous release artifact and rehearse restoration in staging. Review errors and availability daily during beta, triage feedback weekly and review dependencies, access privileges and costs monthly. Never log research content or secrets. If a privacy or authorization issue occurs, restrict access, preserve minimal incident evidence and notify the responsible operator for appropriate response. Roll back application code to the previous tested build; do not blindly roll back database migrations. Keep payments in test mode.

## 6. Launch decision
The authorized operator must approve release evidence and obtain professional legal/security review before public access. No real payments, public deployment, account activation or domain purchase is performed by this package.
