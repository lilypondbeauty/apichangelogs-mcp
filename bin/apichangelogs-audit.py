#!/usr/bin/env python3
"""
apichangelogs-audit — Zero-dependency AI model deprecation & billing-cliff auditor.

Scans a repository for hardcoded AI model IDs (OpenAI, Anthropic, Google Gemini, DeepSeek,
Mistral, xAI, AWS Bedrock, Azure AI) and verifies them against https://apichangelogs.com/api/v1/audit.
Only the extracted list of model ID strings is sent — zero source code or secrets ever leave your machine.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_URL = os.environ.get("APICHANGELOGS_API_URL", "https://apichangelogs.com/api/v1/audit")

SCAN_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".rb", ".php", ".cs",
    ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf",
    ".sh", ".bash", ".env.example", ".env.sample", ".md",
}

SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build",
    "target", ".next", ".nuxt", ".cache", "vendor", ".tox", "coverage",
}

# Targeted regex matching real provider model identifiers while avoiding generic words
MODEL_RE = re.compile(
    r"""(?<![A-Za-z0-9_./-])("""
    r"""(?:openai/|anthropic/|google/|deepseek/|mistralai/|x-ai/|meta-llama/|qwen/|cohere/|azure/|bedrock/|vertex_ai/)?"""
    r"""(?:"""
    r"""gpt-(?:3\.5|4|4o|4\.1|4\.5|5|6|realtime|audio|image|oss)[a-zA-Z0-9._-]{0,36}"""
    r"""|o[1345](?:-mini|-preview|-pro|-high|-low)?(?:-\d{4}-\d{2}-\d{2})?"""
    r"""|chatgpt-4o-latest"""
    r"""|text-embedding-(?:ada-002|3-small|3-large)"""
    r"""|tts-1(?:-hd)?|whisper-1|dall-e-[23]"""
    r"""|claude-(?:instant|2|2\.1|3|3-5|3\.5|3-7|3\.7|sonnet|opus|haiku|fable|mythos)[a-zA-Z0-9._-]{0,36}"""
    r"""|gemini-(?:1\.0|1\.5|2\.0|2\.5|3|4|pro|flash|ultra|embedding)[a-zA-Z0-9._-]{0,36}"""
    r"""|deepseek-(?:chat|reasoner|coder|r1|v[234][a-zA-Z0-9._-]{0,28})"""
    r"""|grok-(?:1|2|3|4|beta|vision|code)[a-zA-Z0-9._-]{0,28}"""
    r"""|(?:mistral|codestral|pixtral|ministral)-(?:large|medium|small|tiny|nemo|latest|\d{4})[a-zA-Z0-9._-]{0,24}"""
    r"""|command-r(?:-\d{2}-\d{4}|-plus)?"""
    r"""|sonar-(?:pro|reasoning|deep-research)[a-zA-Z0-9._-]{0,24}"""
    r"""))(?![A-Za-z0-9_.-])"""
)


def extract_models(root: Path, max_files: int = 1500) -> dict[str, list[str]]:
    """Return mapping: model_id -> list of relative file:line locations (capped)."""
    found: dict[str, list[str]] = {}
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".git")]
        for fn in filenames:
            p = Path(dirpath) / fn
            ext = p.suffix.lower()
            if ext not in SCAN_EXTS and not fn.endswith((".env.example", ".env.sample")):
                continue
            try:
                if p.stat().st_size > 512_000:
                    continue
                text = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            scanned += 1
            rel = str(p.relative_to(root))
            for lineno, line in enumerate(text.splitlines(), 1):
                for m in MODEL_RE.finditer(line):
                    mid = m.group(1).strip(".,;:")
                    if len(mid) < 4 or mid.endswith(("-", "_", ".")):
                        continue
                    locs = found.setdefault(mid, [])
                    if len(locs) < 5:
                        locs.append(f"{rel}:{lineno}")
            if scanned >= max_files:
                return found
    return found


def call_audit_api(models: list[str], project_name: str | None) -> dict:
    payload = json.dumps({"project_name": project_name, "models": models[:50]}).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "apichangelogs-audit-cli/1.0 (+https://github.com/lilypondbeauty/apichangelogs-mcp)",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def format_markdown(result: dict, locations: dict[str, list[str]]) -> str:
    s = result["summary"]
    lines = [
        f"## ApiChangelogs Model Audit — {result.get('project_name') or 'Repository'}",
        "",
        f"**Checked:** `{s['checked']}` · **Critical:** `{s['critical']}` · **Warnings:** `{s['warning']}` · **Clean:** `{s['ok']}`",
        f"**Permanent Verified Report:** {result['report_url']}",
        "",
        "| Severity | Model ID | Status | Sunset | Locations | Finding / Migration |",
        "|---|---|---|---|---|---|",
    ]
    for f in result.get("findings", []):
        mid = f["input"]
        locs = ", ".join(f"`{x}`" for x in locations.get(mid, [])[:2]) or "—"
        msg = f["message"]
        if f.get("replacement"):
            msg += f" → Replace with `{f['replacement']}`"
        link = f"[`{mid}`]({f['canonical_url']})" if f.get("canonical_url") else f"`{mid}`"
        lines.append(
            f"| **{f['severity'].upper()}** | {link} | `{f.get('status', 'unknown')}` | "
            f"`{f.get('deprecation_date') or '—'}` | {locs} | {msg} |"
        )
    lines.append("")
    lines.append("_Verified via [ApiChangelogs.com](https://apichangelogs.com) Zero-Auth Audit API._")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit hardcoded AI model IDs for sunsets and hidden billing cliffs.")
    ap.add_argument("path", nargs="?", default=".", help="Directory to scan (default: current directory)")
    ap.add_argument("--models", nargs="*", help="Explicit model IDs to check instead of scanning files")
    ap.add_argument("--project", default=None, help="Project or repository name for the report header")
    ap.add_argument("--fail-on", choices=("none", "critical", "warning"), default="none", help="Exit with code 1 if findings reach threshold")
    ap.add_argument("--json", dest="as_json", action="store_true", help="Print raw JSON response")
    ap.add_argument("--markdown", action="store_true", help="Print GitHub-flavored Markdown table")
    args = ap.parse_args()

    locations: dict[str, list[str]] = {}
    if args.models:
        model_list = list(dict.fromkeys(args.models))
        proj = args.project or "cli-check"
    else:
        root = Path(args.path).resolve()
        locations = extract_models(root)
        model_list = sorted(locations.keys())
        proj = args.project or os.environ.get("GITHUB_REPOSITORY") or root.name

    if not model_list:
        print("No hardcoded AI model IDs detected.")
        return 0

    try:
        res = call_audit_api(model_list, proj)
    except urllib.error.HTTPError as e:
        print(f"API error HTTP {e.code}: {e.read().decode('utf-8', 'ignore')}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"Failed to contact {API_URL}: {e}", file=sys.stderr)
        return 2

    md = format_markdown(res, locations)
    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file:
        try:
            with open(summary_file, "a", encoding="utf-8") as fh:
                fh.write(md)
        except OSError:
            pass

    if args.as_json:
        print(json.dumps(res, indent=2))
    elif args.markdown:
        print(md)
    else:
        s = res["summary"]
        print(f"ApiChangelogs Audit ({proj}): {s['checked']} checked | {s['critical']} critical | {s['warning']} warning | {s['ok']} ok")
        print(f"Verified Report URL: {res['report_url']}\n")
        for f in res.get("findings", []):
            locs = f" [{', '.join(locations.get(f['input'], [])[:2])}]" if locations.get(f["input"]) else ""
            repl = f" | Migrate -> {f['replacement']}" if f.get("replacement") else ""
            print(f"  [{f['severity'].upper():8s}] {f['input']}{locs}: {f['message']}{repl}")

    s = res["summary"]
    if args.fail_on == "critical" and s["critical"] > 0:
        return 1
    if args.fail_on == "warning" and (s["critical"] > 0 or s["warning"] > 0):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
