# ApiChangelogs MCP & Model Sunset Auditor

[![Official MCP Registry](https://img.shields.io/badge/MCP%20Registry-com.apichangelogs%2Fledger-0d9488)](https://registry.modelcontextprotocol.io/v0/servers?search=apichangelogs)
[![Zero Auth](https://img.shields.io/badge/Auth-None%20(Free)-2563eb)](https://apichangelogs.com/mcp-docs)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate)](LICENSE)

Give AI coding agents (**Claude Code, Cursor, Codex, Windsurf, VS Code**) and CI pipelines real-time ground truth on:

- **AI Model Deprecations & Sunset Dates** — 8,300+ models and 1,600+ verified shutdown schedules (OpenAI, Anthropic, Google Gemini, AWS Bedrock, Azure AI, Mistral, DeepSeek, xAI, OpenRouter)
- **Hidden Billing Cliffs** — 850+ models with >128k / >200k / >272k long-context price multipliers, extended (>1h) cache write surcharges, and audio token multipliers
- **Silent Pricing & Documentation Diffs** — append-only ledger with SHA-256 provenance updated every 6 hours
- **Normalized Official API Changelogs** — OpenAI OpenAPI & SDK, Anthropic, Google GenAI, Stripe OpenAPI, GitHub, Cloudflare, Vercel, Supabase, Resend, Twilio, ElevenLabs, and MCP Spec
- **Shareable PR Audit Reports** — batch-audit model IDs in a repository and mint a permanent proof URL (`https://apichangelogs.com/audit/<id>`)

No signup. No API key. Stateless Streamable HTTP.

---

## 1. Connect Remote MCP (Zero-Auth, 10 Seconds)

Add this to your MCP configuration (**Cursor**, **Claude Code**, **Windsurf**, **Codex**, **VS Code**):

```json
{
  "mcpServers": {
    "apichangelogs": {
      "url": "https://apichangelogs.com/mcp"
    }
  }
}
```

### Available MCP Tools

| Tool | Purpose |
|---|---|
| `check_model_status` | Verify if a model ID is active, deprecated, or retired, with exact shutdown date, replacement, $/1M pricing, and billing traps |
| `audit_models` | Batch-audit model IDs from code/config and mint a permanent shareable proof URL (`https://apichangelogs.com/audit/<id>`) |
| `upcoming_sunsets` | List models shutting down within the next `N` days (optional `provider` filter) |
| `get_billing_traps` | Find models with hidden long-context multipliers or extended cache surcharges |
| `get_recent_diffs` | Fetch verified append-only diffs of pricing shifts, sunset announcements, and official doc edits |
| `search_changelogs` | Search normalized official API changelogs across 15+ AI & developer platforms |

---

## 2. Run the Zero-Dependency CLI Auditor Locally

Scans your repository locally for hardcoded model IDs and sends **only the extracted model name strings** (never source code or secrets) to `https://apichangelogs.com/api/v1/audit`:

```bash
# Audit current directory
python3 bin/apichangelogs-audit.py .

# Audit explicit model IDs and print Markdown table
python3 bin/apichangelogs-audit.py --models gpt-4o-2024-08-06 claude-sonnet-4-5 gemini-2.5-flash --markdown

# Fail CI if any retired or <=90d deprecated model is found
python3 bin/apichangelogs-audit.py . --fail-on critical
```

---

## 3. Add to GitHub Actions (Automatic PR Sunset Checks)

Drops a clean Markdown audit summary + permanent verification link right into your workflow Job Summary:

```yaml
name: AI Model Sunset Audit
on: [pull_request]

jobs:
  model-audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: lilypondbeauty/apichangelogs-mcp@v1
        with:
          fail-on: critical
```

---

## 4. Direct Zero-Auth REST API & Machine Discovery

```bash
# Check one model
curl -s https://apichangelogs.com/api/v1/models/gpt-4o-2024-08-06 | jq

# Upcoming sunsets in next 90 days
curl -s "https://apichangelogs.com/api/v1/sunsets?days=90" | jq

# Latest verified silent diffs
curl -s "https://apichangelogs.com/api/v1/diffs?days=14" | jq
```

Discovery manifests:
- `https://apichangelogs.com/llms.txt` & `https://apichangelogs.com/llms-full.txt`
- `https://apichangelogs.com/.well-known/mcp.json`
- `https://apichangelogs.com/.well-known/agent-card.json` (A2A)
- `https://apichangelogs.com/.well-known/ai-catalog.json`
- `https://apichangelogs.com/openapi.json`
- `https://apichangelogs.com/feed.xml` (Atom)

---

## License

Code in this repository is licensed under the [MIT License](LICENSE). Ledger data served by `apichangelogs.com` is published under CC-BY-4.0.
