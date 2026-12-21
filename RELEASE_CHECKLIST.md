# NurseScholar V16 — Release checklist

## Verified locally
- [x] 13 automated backend HTTP tests passed.
- [x] Three inline JavaScript blocks passed Node syntax checking.
- [x] 60 probability-function comparisons against SciPy passed (incomplete beta, upper incomplete gamma and two-sided Student t probabilities).
- [x] Corrected the continued-fraction convergence check to run after the second coefficient of each iteration.
- [x] Student and administrator guides supplied.

## Outstanding launch gates
- [ ] Chromium desktop/mobile interaction tests: navigation was blocked by environment policy for both file and localhost URLs.
- [ ] Complete statistical workflow tests with known datasets, missing values, extreme values and assumption warnings.
- [ ] Visual Word/PDF export review and accessibility testing.
- [ ] Live PubMed/Crossref, AI, Supabase authentication and database integration checks.
- [ ] Cross-account isolation, quota concurrency, authorization, account deletion and payment test verification.
- [ ] Docker, DNS, TLS and private staging access tests.
- [ ] Production-grade server, restrictive CSP, shared-browser data isolation, independent security review and load tests.
- [ ] Domain/trademark review, legal/privacy review, support process and operational ownership.
- [ ] Public deployment approval. Real payments remain disabled; no production readiness is claimed.

## Test commands
`python -m unittest discover -s tests`

Optional numerical regression: `python tests/check_statistics.py` (requires SciPy and Node.js).

## V15 additions
- [x] Offline configuration preflight and six unit tests.
- [x] Fixed billing origin mismatch in HTTPS staging and reject non-test payment keys at startup.
- [x] 19 local unit/HTTP tests and 60 numerical probability comparisons passed.
- [ ] Actual remote service configuration and all private beta acceptance scenarios remain untested.

## V16 regression results
- [x] 19 local unit/HTTP tests passed again.
- [x] 60 numerical probability comparisons passed again.
- [x] Three inline scripts passed Node syntax checks.
- [ ] Public launch remains blocked by outstanding gates above.
