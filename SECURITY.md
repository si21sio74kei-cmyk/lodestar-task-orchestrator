# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 1.2.x | Yes |
| 1.1.x | No (upgrade to 1.2.x) |
| 1.0.x | No (upgrade to 1.2.x) |

## Threat model

Lodestar scans local skill directories and can download skills from GitHub into your agent's skill library. The main risk is installing an unsafe third-party skill. `github_skill.py` runs these checks before writing files:

- **Frontmatter check:** verifies `SKILL.md` includes `name` and `description`.
- **Dangerous pattern scan:** blocks patterns such as `rm -rf /`, `curl|bash`, `wget|bash`, `eval()`, `shell=True`, `os.system`, `del /f /s`, disk format commands, `chmod 777`, and obvious hardcoded API keys.
- **Path traversal check:** rejects `..` entries and symlinks inside downloaded archives.
- **Size limits:** caps individual files at 2 MB, a single skill directory at 30 MB, and downloaded repository zips at 150 MB.
- **Overwrite guard:** refuses to overwrite existing skills unless `--overwrite` is passed (and backs up the old copy to `.bak`).
- **Dry-run mode:** `--dry-run` inspects and audits without writing to disk.

## What Lodestar does not do

- Does not write to remote repositories, push commits, or open pull requests.
- Does not ask for or store credentials (it only reads `GITHUB_TOKEN` or `GH_TOKEN` from the environment if you want higher GitHub API limits).
- Does not execute downloaded skills. It only copies files after running advisory checks.

## Reporting a vulnerability

Please do not open a public issue for security bugs. Report them privately through GitHub Security Advisories on this repository, with reproduction steps and expected impact. I aim to acknowledge reports within 72 hours.

## User responsibility

Automated static checks reduce risk, not eliminate it. Skim any third-party skill before letting an agent run its scripts, and only install from repositories you trust.
