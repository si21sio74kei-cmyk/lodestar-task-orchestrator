# Changelog

All notable changes to Lodestar are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.0.0] - 2026-12-20

### Added
- Initial public release.
- Three-phase meta-skill workflow: clarify to ≥95% → plan & confirm → dispatch & build.
- 6-dimension weighted confidence scoring with an explicit ≥95% gate.
- `scripts/skill_paths.py`: cross-platform / cross-agent skill-library auto-detection (WorkBuddy, Gemini CLI, Claude Code, Cursor, Codex, OpenCode, generic `.agents/skills`), env-var overrides, interpreter self-location.
- `scripts/scan_skills.py`: whole-ecosystem scan, project profile, weighted match with `core/support/backup` tiers, composite-task decomposition, success-memory recall/record, skill health check.
- `scripts/github_skill.py`: GitHub skill search / inspect / security-audit / deploy with `--dry-run`.
- Stdlib `urllib` fallback so `requests` is optional.
- Cross-session `问题清单.md` issue-tracking mechanism.
- English and Simplified Chinese READMEs; MIT license; CONTRIBUTING / SECURITY / GROWTH docs.

### Notes
- All user-specific paths and personal success-history records were removed before release; `data/success_memory.json` ships empty.
