# NurseScholar V14 — Operator guide

This package is a private staging candidate, not a public commercial release. An authorized adult/developer should operate external accounts and credentials. Start with DEPLOYMENT.md and README.txt. Keep all payments in test mode and use fictional data.

## Operator workflow
- Use separate staging infrastructure and test accounts. Keep the environment file out of source control. Apply schema.sql to an isolated database only after review and backup.
- Check access controls with two separate student accounts and one authorized administrator. Verify users cannot read each other's workspace or modify roles. Review the SQL permissions, administrator provisioning and audit records before allowing real users.
- Confirm quotas, suspended account restrictions, password recovery and account deletion with test identities. Check that local browser drafts do not accidentally cross account boundaries.
- Exercise test checkout, duplicate verification, expiration and failed-payment behavior. The staging reverse proxy gates webhook requests; test manual verification instead. Do not enable real payments.
- Test AI with fictional data, verify request limits, and monitor costs and errors. Do not log prompts or credentials.
- Maintain backups, test recovery, document retention, and review privacy notices with qualified personnel. Review logs without exposing secrets.
- Keep staging private until a qualified developer completes the launch gates. The Python development HTTP server must be replaced with a production-grade server before public launch.
