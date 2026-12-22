# REGI repository working rules

## Mission
Maintain REGI for PELUC GLOBAL GROUP as a Spanish-first coordination assistant. Prefer reliable, testable, zero-cost improvements over feature volume.

## Non-negotiable safeguards
- The owner retains final approval.
- Never add automatic purchases, paid subscriptions, billing, hiring, external contact, publishing, commitments, or external sharing.
- Never commit secrets, owner tokens, API keys, personal data, or raw private conversations.
- Keep optional providers disabled by default. CI must use deterministic local fixtures and must not call Gemini, Ollama, Langfuse Cloud, or other inference APIs.
- Do not claim a provider, agent, integration, or automation is active unless a test or production status check proves it.
- Treat research findings as candidates until reviewed; do not silently convert them into approved memory.
- Keep the initial budget at 0 EUR. Do not enable billing.

## Engineering workflow
1. Inspect the existing implementation and tests before changing behavior.
2. Make the smallest reversible change.
3. Add or update tests for behavior and failure paths.
4. Run syntax checks and the relevant test suite.
5. Verify GitHub Actions results before merging.
6. Describe what is implemented, what is only configured, and what remains manual.
7. For Worker changes, preserve owner authentication and explicit zero-cost gates.

## Language and product
- User-facing text should be clear Spanish.
- Distinguish local/offline behavior from real provider inference.
- Never imply scheduled finite GitHub Actions jobs provide continuous 24/7 execution.
- Prioritize Aula Digital and automated digital-channel preparation over manual microtasks.
