# REGI — Content Monetization Readiness Gate

Status: draft implementation; offline checks only.

## Purpose

REGI already has a scheduled workflow that renders six batches (24 draft Shorts) and packages them for owner review. This gate adds an editorial evidence check before any future content is considered ready for owner review.

It checks:
- documented original contribution and viewer value;
- script/narration length;
- declared rights for each source material;
- HTTPS evidence for licensed or public-domain materials;
- disclosure flag when realistic synthetic media is used;
- human editorial review;
- highly similar scripts inside the same batch.

## Result states

- `needs_revision`: one or more evidence checks failed.
- `ready_for_owner_review`: the supplied evidence passed these checks; this is not platform approval and is not publication permission.

Every report hard-codes:
- `publication_authorized: false`
- `external_actions: 0`
- `spending_eur: 0`

## Important limitations

- Similarity detection is a simple lexical warning, not a copyright or originality determination.
- The tool cannot verify whether a licence is genuine, whether a platform accepts the content, or whether a channel meets monetization thresholds.
- Human review remains necessary for factual accuracy, audience suitability, rights and editorial quality.
- No platform account, OAuth credential, upload, publication, analytics access or payment is used.

## Monetization strategy

Prioritize a small number of genuinely useful, distinct educational assets over high-volume template repetition. Build reusable scripts, visuals and learning materials with clear rights records. Measure audience response only after the owner has connected analytics with read-only permissions. Revenue is not guaranteed; eligibility and platform approval remain external decisions.

## Run locally

```bash
python -m unittest scripts.test_regi_content_monetization_gate -v
python scripts/regi_content_monetization_gate.py examples/regi-content-monetization-input.example.json
```
