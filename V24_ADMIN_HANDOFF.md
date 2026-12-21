# V24 — administration and operational monitoring

## Implemented
- Administrator-only aggregate RPC with whole-project account counts, UTC registrations today, student/suspension counts, manually assigned premium plans, active test entitlements, backup count and daily AI quota consumption.
- Dashboard distinguishes the whole-project summary from the existing list of up to 200 recent accounts. Test entitlements are not real revenue; AI quota consumed is not successful responses.
- Account changes require confirmation. Administrator records cannot be edited through the UI or existing RPC. Dashboard generation guards discard stale asynchronous responses and clear displayed account information on authentication events.
- WSGI errors log status code and duration only; no request paths, queries, IPs, credentials or research text are added by this logging code. This is not continuous uptime monitoring or full server telemetry.

## Administrator acceptance
In a disposable Supabase staging project, execute the updated schema and rollback-only tests/database_isolation.sql. Verify anonymous and student accounts cannot access admin summary/list or modify roles; verify an authorized administrator sees the correct counts with synthetic accounts. Verify account changes, suspension, sign-out and stale response handling in a real browser. Review the scope and retention of all infrastructure, provider and proxy logs separately; the app-level logging change does not control those systems.

Run all offline checks from the development branch:
    python -m unittest discover -s tests -v
    node --test tests/test_workspace_storage.js

The new WSGI regression test checks that error logs contain status/duration but not the synthetic request path or host. SQL tests and all 36 Python tests remain unexecuted. The earlier V21 handoff reports six passing storage unit tests, not live browser verification.

## Operational responsibilities
An authorized administrator should set up restricted host monitoring, alerts for downtime and resource exhaustion, backup restoration rehearsals, dependency review and an approved incident response/privacy policy. Do not share logs with identifying information or secrets. Keep initial staging password-protected, use fictional accounts and records, and leave AI and payments disabled. No public deployment or real subscriptions. Main remains unchanged.
