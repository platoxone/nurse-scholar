# V18 private staging upgrade — review notes

The Docker image now uses Gunicorn with a WSGI compatibility adapter. The original local command `python server.py` is unchanged. One threaded worker preserves the existing process-local request counters; these counters are not distributed rate limits. The dependency is pinned in requirements.txt but must undergo a dependency/security review before release.

## Offline acceptance

From the project directory with Python 3.12:

    python -m unittest discover -s tests -v
    python -m compileall -q server.py billing.py wsgi_app.py tests

The new tests cover the local HTTP server and WSGI interface. They do not contact external services. Prior V17 results are not evidence that these new tests pass.

## Administrator-only staging acceptance

Keep the existing private HTTPS reviewer gate, use fictional records, and leave payment credentials blank. An authorized administrator must build and verify the Docker image, confirm health checks and ensure only the reverse proxy is internet-facing. Use the existing DEPLOYMENT.md instructions; do not use the development server as a public service.

## Staging authentication compatibility (V19 candidate)

The browser sends its student token in X-NurseScholar-Session on same-origin application API requests. Caddy retains Basic authentication for the reviewer gate and removes the reviewer Authorization header before proxying. The backend accepts only a single valid student session header and still validates student credentials with Supabase. Never log this header, add it to analytics, or disclose it in screenshots. No cloud credentials are required by the offline tests.

Verify this arrangement in a real browser with the private HTTPS proxy before using test accounts. Anonymous access must remain denied, and reviewer credentials alone must never authorize student operations. Do not remove the access gate.

## Outstanding release gates

- Execute regression tests and review failures; build and smoke-test the image.
- Verify anonymous requests are denied, TLS works, and backend port is private.
- Review the WSGI compatibility adapter, dependency pin, header policy, and proxy request limits.
- Verify private access and application-token authentication coexist in the live staging browser.
- Configure isolated test database and verify row-level access, registration and deletion.
- Test statistical accuracy, mobile accessibility, backups, rate limits and data isolation.
- Complete independent privacy, security and load review before public release.

No production certification, public deployment, external account setup, real data use or live payments are authorized by this change.
