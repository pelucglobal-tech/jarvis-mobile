---
name: regi-release-safety
description: Prepare safe REGI releases and deployments while protecting the owner approval boundary, zero-cost configuration, and production stability.
---

# REGI release safety skill

## Before release
1. Review the diff and identify Worker, frontend, database, workflow, and prompt changes.
2. Check for accidental secrets, credentials, personal data, and unsafe logging.
3. Verify database migrations are additive, repeatable where possible, and have a rollback or recovery note.
4. Confirm provider flags are explicit and defaults remain safe.
5. Run syntax, unit, policy, and relevant integration tests.
6. Verify the exact commit and required GitHub checks.

## Deployment rules
- Deploy only through the repository's established workflow.
- Never turn on agent inference, billing, external publication, or external integrations as a side effect of deployment.
- Do not expose local Ollama ports or private observability endpoints to the public Internet.
- Keep Langfuse disabled until local resources, retention, access controls, and redaction are reviewed.
- A green deployment is not proof of model inference, user-visible correctness, or 24/7 operation.

## After release
- Verify health/status endpoints without exposing credentials.
- Confirm the deployed commit/version and inspect smoke-test outcomes.
- Report verified status, failed checks, and any remaining manual action in Spanish.
