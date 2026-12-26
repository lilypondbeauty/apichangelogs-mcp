# AGENTS.md — Repository Guide for Coding Agents

This repository provides the official CLI auditor, GitHub Action (`action.yml`), Agent Skill (`SKILL.md`), and MCP Registry manifest (`server.json`) for **ApiChangelogs.com**.

## Quick Verification Commands
- Syntax check CLI: `python3 -m py_compile bin/apichangelogs-audit.py`
- Run live audit against explicit models: `python3 bin/apichangelogs-audit.py --models gpt-4o-2024-08-06 claude-sonnet-4-5`
- Validate `server.json` & `glama.json`: `python3 -m json.tool server.json >/dev/null && python3 -m json.tool glama.json >/dev/null`

## Design Constraints
- `bin/apichangelogs-audit.py` must remain **100% Python standard library** (zero external dependencies) so it works out-of-the-box in any CI runner or developer shell.
- Privacy guarantee: the CLI must **never** transmit file contents, environment variables, or credentials — only the list of matched model identifier strings and optional project name.
