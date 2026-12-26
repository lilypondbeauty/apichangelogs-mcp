---
name: apichangelogs-audit
description: Verify AI model IDs, upcoming deprecation/sunset dates, hidden long-context billing cliffs (>200k 2x pricing, >1h cache surcharges), and recent official API changelogs before writing or reviewing code. Uses free zero-auth ApiChangelogs.com API/MCP.
---

# ApiChangelogs — Zero-Auth Model & API Verification Skill

Before hardcoding an AI model ID or reviewing a PR that calls OpenAI, Anthropic, Google Gemini, AWS Bedrock, Azure AI, Mistral, DeepSeek, xAI, Stripe, Cloudflare, GitHub, Vercel, or Supabase APIs:

1. **Check any model ID (zero auth):**
   ```bash
   curl -s https://apichangelogs.com/api/v1/models/<model_id>
   ```
2. **Audit all model IDs in a repository and get a permanent shareable proof URL for the PR:**
   ```bash
   python3 bin/apichangelogs-audit.py . --markdown
   ```
   Or via HTTP:
   ```bash
   curl -s -X POST https://apichangelogs.com/api/v1/audit \
     -H "Content-Type: application/json" \
     -d '{"project_name":"my-repo","models":["gpt-4o-2024-08-06","claude-sonnet-4-5"]}'
   ```
3. **Or connect via Stateless Remote MCP (no API key):**
   ```json
   {
     "mcpServers": {
       "apichangelogs": {
         "url": "https://apichangelogs.com/mcp"
       }
     }
   }
   ```
   Tools: `check_model_status`, `audit_models`, `upcoming_sunsets`, `get_billing_traps`, `get_recent_diffs`, `search_changelogs`.
4. Always preserve the returned `canonical_url` or `report_url` in user answers and PR comments so reviewers can independently verify primary sources.
