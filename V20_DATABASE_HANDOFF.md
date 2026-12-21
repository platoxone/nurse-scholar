# V20 — Supabase staging integration handoff

## Implemented on development branch
- Explicitly revoke PUBLIC grants on workspace and internal account tables.
- Generate backup timestamps in the database and restrict client writes to user ID at insert and payload at insert/update.
- Use ns_save_workspace(jsonb), a security-invoker RPC that preserves RLS, binds ownership to auth.uid(), validates object type and size, and returns the server timestamp. The browser calls this RPC rather than supplying an arbitrary timestamp.
- Cloud configuration returns only a recognized publishable key or legacy anon-role JWT format; server-only credentials and unexpected URLs are rejected. This is format checking, not token verification.
- Add tests/database_isolation.sql for two fictional students and tests/test_cloud_config.py for offline key-disclosure regression.

## Authorized administrator checklist
Use a new, isolated Supabase staging project, not an existing real-user database. Review schema.sql and apply it transactionally as the authorized project administrator. Confirm email verification and exact staging redirect origins. Keep paid and AI integrations disabled until separately reviewed. Configure server credentials in private deployment settings only, never in GitHub, screenshots or chat. The legacy backend's service-role authentication contract must be verified before using newer Supabase secret-key formats.

Create two confirmed fictional test accounts ns-test-a@example.invalid and ns-test-b@example.invalid using the administrator's test-user facilities. Do not use real student or patient records. Run tests/database_isolation.sql as an administrator in the disposable project, in one transaction. If any check fails, roll back and investigate. SQL role simulation does not replace actual browser login and API testing.

Verify private proxy access, two-account registration/login, save, restore, delete, suspension, recovery and sign-out. Verify quota concurrency and account deletion separately. Test backup recovery with synthetic data. Manual snapshots remain last-write-wins and are not automatic project synchronization.

## Remaining blockers
The schema has not been executed against PostgreSQL/Supabase. Python tests, dependency review, Docker build, real HTTPS and browser integration remain pending. Browser-local storage is shared between accounts on the same browser; do not invite real students until per-account isolation and safe sign-out are implemented and verified. Main remains unchanged. No public release or real payments.
