---
name: regi-qa
description: Validate REGI code, API modes, agent execution metadata, and zero-cost safety before changes are merged. Use for code changes, bug fixes, releases, or CI failures.
---

# REGI QA skill

## Procedure
1. Identify changed files and the affected runtime (browser UI, Cloudflare Worker, D1, workflow, prompt).
2. Inspect existing tests and preserve their conventions.
3. Add regression tests for both success and failure paths.
4. Run `node --check` for changed JavaScript and the relevant `node --test` tests.
5. For Promptfoo, use only the deterministic fixture profile in CI. Never use live model providers in CI.
6. Verify mode metadata accurately distinguishes `local`, `gemini`, and `error`.
7. Confirm no secrets, tokens, private messages, or personal data are logged.
8. Inspect workflow results; do not merge on a failed or pending required check.

## Acceptance checklist
- [ ] Tests pass.
- [ ] Local mode does not call external inference.
- [ ] Provider failure cannot be displayed as successful inference.
- [ ] Owner authentication and zero-cost checks remain intact.
- [ ] No external action or billing path was introduced.
- [ ] Final report separates verified behavior from assumptions.

## Reporting
Return a concise Spanish report with changed files, tests run, CI status, known limitations, and any manual step still required.
