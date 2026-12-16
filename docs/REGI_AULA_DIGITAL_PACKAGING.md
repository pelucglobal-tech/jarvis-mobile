# REGI — Local digital product packaging

This workflow packages an existing Aula Digital product folder into a ZIP draft and records SHA-256 hashes for its source files.

## Safety
- Local file packaging only; no network, store, payment processor, customer list, OAuth or external upload.
- Default status is `draft_for_owner_review`.
- `--owner-approved` records a review flag only. It never sets `publication_authorized` or `payment_collection_enabled`.
- Missing files cause a closed failure.
- The package contains source Markdown and a manifest; it does not render PDF or claim legal/monetization approval.

## Example

```bash
python scripts/regi_aula_digital_packager.py \
  --source products/aula-digital/kit-practico-ia-v1 \
  --output dist/kit-practico-ia-v1.zip \
  --name "Kit práctico de IA"
```

The example becomes runnable in the main branch after the first product package is merged. Generated ZIPs belong in a local build output and are not committed automatically.
