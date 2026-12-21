# V23 — AI research tutor integration

The AI tutor now validates privacy confirmation, message roles and sequence, conversation length and provider responses. It supports educational research guidance, source verification, methodological feedback and interpretation of statistics without inventing citations or data. It does not have a live literature-search tool or clinical decision-making capability.

The server retains authenticated account and quota checks before contacting the provider. The initial Docker Compose configuration explicitly disables live AI; no API credentials are included. Any later activation must be approved and managed by an authorized adult/developer in an isolated staging environment, with fictional inputs, appropriate provider safeguards for the intended student age group, and a reviewed budget and privacy policy.

The request sets store=false; this is not a guarantee of zero provider retention. Never send identifiable student, patient or participant information. No live provider connection or billing has been tested.

## Verification
Run the complete Python and JavaScript test suites, including tests/test_research_ai.py, and the previous database isolation checks. Verify disabled-by-default behavior, session and quota checks, error handling, privacy consent, incomplete answers and safe educational responses before any controlled live pilot. Review the Docker image and dependency versions. Keep the reviewer gate intact.

Main remains unchanged. Do not merge or launch publicly before the prior security, database and hosting acceptance gates pass.
