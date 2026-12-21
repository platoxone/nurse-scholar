# NurseScholar V17 — Private staging hosting handoff

This package retains V16 code. It is not a public production release. Use fictional research records only; keep payments disabled. An authorized adult or developer must own external service accounts, credentials and billing.

## 1. Local acceptance
Extract the ZIP, open the project directory in a terminal and run `python server.py`. Visit http://localhost:8000. In another terminal run `python -m unittest discover -s tests`. Confirm project creation, sample-size calculation, anonymized CSV analysis and document export using invented examples. Back up local projects before changes.

## 2. Private staging handoff
Have the authorized administrator provision a dedicated Docker-capable host and a DNS hostname pointing to it. No particular provider is required. Follow DEPLOYMENT.md for the supplied Compose and Caddy configuration. Only the reverse proxy should be internet-facing; the development Python server must not be exposed directly. Keep the reviewer access gate and search engine exclusion enabled. Use separate staging accounts and do not upload personal or clinical records.

## 3. Service readiness
The administrator should configure a separate test Supabase project, review schema.sql and verify row-level access with two test accounts. AI is optional and needs server-side configuration; never put secrets in the HTML, repository or chat. Leave payment keys blank initially. The preflight.py script checks environment variable formats only, not connectivity or permissions. See BETA_PLAN.md for acceptance scenarios.

## 4. Evidence to collect before launch
- Anonymous HTTPS request denied; authorized reviewer can reach homepage and /health.
- Valid certificate and exact hostname; backend port not publicly exposed.
- Two test accounts cannot read or modify one another's data.
- Research exports and statistics checked against known examples.
- AI consent and quota enforcement tested with fictional content.
- Account deletion, local storage isolation and backup restoration verified.
- Independent security, accessibility, privacy and production server review signed off.

Record the date, tester, expected outcome, actual outcome and evidence in BETA_FEEDBACK.csv. Do not record credentials. Public release is blocked until outstanding items in RELEASE_CHECKLIST.md are resolved. The provided proxy intentionally blocks external payment webhook delivery; no real payments.

## 5. Rollback
Keep a verified copy of the V16 package and staging data backup. If acceptance fails, stop staging using the documented Compose shutdown command without deleting volumes; investigate in private. Do not remove the access gate to troubleshoot.

## V17 verification
19 local unit/HTTP tests passed on the retained V16 source. Docker is not installed in the execution environment. No DNS, remote host, credentials, TLS or external integrations have been verified. No live deployment was performed.
