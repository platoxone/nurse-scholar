# V16 private staging deployment
This is a staging candidate, not a production release. Do not use real student or patient information, collect real payments, or expose the Python server directly. An authorized adult/developer should manage cloud accounts, domain and credentials.

## Local review
Run `python server.py` and open http://localhost:8000. Run `python -m unittest discover -s tests` for local tests.

## Private HTTPS staging
1. Use a dedicated staging machine with Docker Compose and a staging DNS hostname pointing at it. Allow inbound 80/443 only. Do not publish the app container port.
2. Copy `.env.example` to `.env` and restrict file access. Set STAGING_DOMAIN and matching PUBLIC_ORIGIN. Set a unique reviewer username. Generate a Caddy password hash using `docker run --rm -it caddy:2-alpine caddy hash-password` and place it in single quotes in `.env` (protect dollar signs). Never commit `.env`. Review the Compose configuration locally without sharing secret output.
3. Run `docker compose up --build -d`. Caddy requests HTTPS certificates when DNS and ports are correct. Visit the HTTPS staging URL and authenticate with the reviewer credentials. Verify anonymous requests are denied. The provided configuration intentionally gates every route, including webhooks; use manual test verification, not public webhook delivery.
4. Use a separate test Supabase project and apply schema.sql after backing up. Set the HTTPS Site URL and allowed redirects to the exact staging origin. Enable email verification and test email delivery. Configure server credentials only through `.env`; the publishable key is intentionally visible in the browser. Keep live payments disabled. AI credentials are optional for offline tools. Do not place secrets in the HTML.
5. Check `/health` through the authenticated HTTPS endpoint; this is liveness only, not database or AI readiness. Configure external monitoring only with appropriate staging access. Use `docker compose logs` for operational checks; do not share logs containing secrets. Shut down with `docker compose down` (do not delete named volumes unless intended).

## Launch gates
- Verify HTTPS, proxy access control, Host/Origin rejection and rate limits.
- Validate two independent test student accounts, admin permissions and quota concurrency.
- Test payment verification with test credentials only; keep test entitlements isolated.
- Validate literature, AI and document tools with synthetic data.
- Review shared browser storage, inline script CSP, privacy, consent, retention and account deletion.
- Perform dependency review, penetration testing, accessibility and load testing. Replace the development HTTP server with a production-grade implementation before public release.
- Manifest and icon are included, but no service worker/offline caching is enabled to avoid caching sensitive workspace content. Installability varies by browser. No public sitemap; robots exclusion and noindex are intentional while private staging is in use.
- Docker, DNS, TLS issuance and cloud integrations require independent testing. No public deployment has occurred.

## V15 preflight
Run `python preflight.py` with the staging environment variables already supplied to the process. It never displays credentials, reads .env automatically, or makes network requests. Resolve configuration issues before integration testing; see BETA_PLAN.md. The billing adapter now accepts the configured HTTPS origin, but the private proxy still blocks public webhook delivery. Manual test verification remains the intended staging workflow.

## V16 handoff
See LAUNCH_PLAN.md for operational ownership, launch gates, student onboarding and rollback planning. Private staging restrictions remain unchanged.
