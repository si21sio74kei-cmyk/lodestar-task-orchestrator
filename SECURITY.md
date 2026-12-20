# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 1.0.x | ✅ |

## Threat model

Lodestar scans local skill directories and can **download skills from GitHub** and deploy them into your agent's skill library. The main risk is a malicious third-party skill. Mitigations in `github_skill.py`:

- **Frontmatter check** — `SKILL.md` must have valid `name` + `description`.
- **Dangerous-command scan** — blocks `rm -rf /`, `curl|bash`, `eval()`, `shell=True`, `os.system`, `del /f /s`, disk format, `chmod 777`, hardcoded API keys.
- **Path traversal check** — rejects `..` paths and symlinks in downloaded archives.
- **Size limits** — 2 MB/file, 30 MB/skill, 150 MB/repo zip.
- **No silent overwrite** — existing skills require `--overwrite` (auto-backup to `.bak`).
- **Dry-run** — `--dry-run` audits without writing anything.

## What Lodestar does NOT do

- Never writes to remote repos, never pushes, never opens PRs.
- Never asks for or stores your credentials (reads `GITHUB_TOKEN` env only for higher API rate limits).
- Never executes downloaded skills — it only deploys them; auditing is advisory.

## Reporting a vulnerability

Please **do not** open a public issue for security problems. Report privately via GitHub Security Advisories ("Report a vulnerability") on this repo. Include reproduction steps and impact. You'll get an acknowledgment within 72 hours.

## User responsibility

Audit results are advisory, not a guarantee. Review any third-party skill before letting an agent execute it. Only install from sources you trust.
