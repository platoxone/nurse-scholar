# V22 — private online hosting handoff

This branch is a candidate for password-protected staging, not public production. No external account, hosting purchase, DNS record, live server or database has been created by this change. An authorized adult/developer must own hosting and billing. Use fictional research records only.

## Changes
- Compose passes only explicitly listed application settings, derives PUBLIC_ORIGIN from STAGING_DOMAIN, and does not pass the reviewer password hash to the app container.
- AI and payment keys are deliberately blank in the initial staging configuration. Do not enable real payments.
- App resource limits, a temporary directory, health-gated proxy startup and proxy request body limits are configured. These defaults are provisional and need container/load testing.
- Docker build excludes archives, common database files and private key files.
- staging_smoke.py checks anonymous denial and authenticated HTTPS health without printing credentials. It refuses redirects and uses normal certificate validation.

## Administrator acceptance
Review the existing DEPLOYMENT.md and V20/V21 handoffs. Before renting a server, execute the offline Python and JavaScript suites and verify the dependency versions and image build. Review Caddy configuration against the installed version (request_body is documented for Caddy 2.10+). Select an authorized administrator-managed Docker host and dedicated staging hostname. Retain Basic authentication and search indexing exclusion. Only the proxy should publish application ports; never expose the local development HTTP server. Keep .env and credentials out of GitHub and chat.

The current Compose file derives PUBLIC_ORIGIN from STAGING_DOMAIN; set both consistently in the administrator's local environment if using the older preflight tool. The older preflight treats optional AI and payment settings as required for an all-pass exit; this is not a reason to enable them. Use the staged release gates instead.

After the administrator has provisioned the private site, run locally:
    python staging_smoke.py https://<actual-private-staging-hostname>

Enter reviewer credentials only into the local prompt. A successful result verifies limited HTTPS access and headers, not database or application readiness. Run the separate SQL isolation script in the disposable test project and verify real browser authentication, logout, data deletion, mobile behaviour and backup recovery. Verify that the backend port is not reachable externally and that the cloud host has appropriate administrative access controls and firewall rules.

## Release decision
Keep the pull request in draft until tests and independent security/privacy review pass. No real student records, public access, real payments or AI traffic in initial staging. Roll back to a known reviewed version if acceptance fails; do not remove the reviewer gate to troubleshoot.
