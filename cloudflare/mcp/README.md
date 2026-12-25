# REGI read-only MCP connector for Claude

This is a separate Cloudflare Worker. It has no D1 binding, no REGI owner token, no AI provider binding, and no write tools.

## Exposed tools

- `get_regi_status`: reads the public REGI health endpoint and returns a small allowlisted status object.
- `read_regi_project_board`: reads one fixed public GitHub work-board file.
- `read_aula_digital_editorial_review`: reads the existing Aula Digital editorial review.
- `read_aula_digital_source_access_report`: reads the existing Aula Digital source-access report.

There is no arbitrary URL, file path, SQL, shell, GitHub write, D1, job execution, publishing, messaging, purchase, or account-management tool. The connector does not persist reports. Claude's analysis must be returned in its conversation and copied to REGI/ChatGPT by the owner for review.

## Authentication

The Worker requires a random bearer key of at least 40 characters. It fails closed with HTTP 503 when the secret is missing and HTTP 401 for a wrong key. Never reuse `REGI_OWNER_TOKEN`, a Cloudflare API token, or any other master credential.

Before merging/deploying:

1. Generate a unique random key with a password manager (at least 40 characters).
2. In GitHub repository Settings -> Secrets and variables -> Actions, create repository secret `REGI_MCP_API_KEY` with that value.
3. Merge this change to `main`. The dedicated workflow deploys the isolated `regi-mcp` Worker and transfers the key as a Cloudflare Worker secret. If the GitHub secret is absent, the deployed MCP endpoint stays disabled (503).
4. In Claude, open Settings -> Connectors -> Add custom connector -> Custom -> Web.
5. Use URL `https://regi-mcp.pelucglobal.workers.dev/mcp`.
6. Select API key authentication, header `Authorization`, and Bearer authentication. Enter the same key. Do not paste it into ChatGPT.
7. Connect and test the four read-only tools. Disconnect the connector if anything unexpected appears.

Claude Free currently supports one custom remote MCP connector. Anthropic's cloud must be able to reach the HTTPS endpoint.

## Cost and permissions

The connector is designed for Cloudflare Workers Free and performs only a few bounded fetches to public sources. No paid AI inference is used. Do not enable billing or add paid services. Cloudflare plan limits still apply; if the free quota or pricing changes, leave the connector disabled until the owner reviews it.

## Local tests

From this directory's parent:

```sh
npm install --prefix cloudflare
npm run --prefix cloudflare test:mcp
```
