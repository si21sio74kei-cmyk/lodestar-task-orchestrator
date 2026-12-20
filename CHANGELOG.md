# Changelog

All notable changes to Lodestar are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- **Bilingual comparison image**: `docs/compare.en.svg` — a pure-English twin of the Chinese `compare.svg`, same visual system and zero external dependencies. `README.md` now renders the English image while `README.zh-CN.md` keeps the Chinese one, so switching README language switches the image.
- **Trilingual showcase site (简体中文 / 繁體中文 / English)**: the site now has a language switcher in the header with `localStorage` persistence and shareable `?lang=zh-CN|zh-TW|en` deep links. All copy, ARIA labels, meta description, page title, and the interactive terminal scenarios switch instantly via a 216-entry dictionary.

### Fixed
- **Skill modified the skill itself instead of the user's project (v1.3.1)**: when invoked inside an agent session, the dispatcher saw only its own `${SKILL_DIR}` path and treated the skill directory as the work object, editing `SKILL.md` / `scripts` instead of the workspace project. Added a top-priority "Rule Zero: Anchor the Work Object" to `SKILL.md` (default target = session workspace, skill dir read-only unless explicitly named), reinforced the handoff-notes and Phase 0 sections, and added a boundary clause to `description` in all three SKILL.md variants. Version bumped to `1.3.1`.
- **`--health` self-check returned `NOT-FOUND`**: the scanner deliberately excludes itself (via `SELF`) to avoid self-referential dispatch, but `resolve_health_target` had no self-fallback, so running a health check on Lodestar itself falsely reported "not found". Added a `SELF` fallback in target resolution.
- **`--profile` had no standalone output branch**: passing `--profile` alone dumped the full skill list instead of a project profile, despite the docs promising profile-only output. Added `print_profile()` plus a dedicated `--profile` branch.
- **`--recall` always returned empty**: `main()` passed `--top` (default `0`) straight into `recall_skills()`, where `top=0` slices to an empty list ("unlimited" semantics vs. "return 0"). Changed to `top or 3`.
- **`--health` wrong exit code**: a `not-found` verdict returned exit code `0` (success) instead of a failure code. Now returns `2` for any verdict other than `healthy`/`warning`.
- **Stale plugin-version dirs inflated scan counts**: WorkBuddy plugin caches accumulate `5.x.y-wb.<hash>` subdirs across upgrades; the recursive walk counted every version, inflating `scanned` and bloating `dropped` dedupe records. Added `_filter_latest_version_dirs()` to keep only the newest version dir per plugin.

## [1.3.0] - 2026-12-20

### Added
- **Comparison graphic** at `docs/compare.svg` — a single-glance "same prompt, two outcomes" visual (without vs. with Lodestar), embedded at the top of both READMEs. Built for community posts (Reddit / HN / X) where a picture beats a paragraph.
- **Research-backed growth strategy** in `GROWTH.md`: star ≠ usage, the three-wave rollout (0–100 / 100–1000 / 1000+), real case numbers, anti-patterns, and posting timing.

## [1.2.0] - 2026-12-20

### Added
- **Progressive-disclosure `references/` directory**:
  - `references/templates.md` with ready-to-use `M`-tier Delta change plan, `L`-tier full framework (module splitting, dependency ordering, explicit assumptions, verifiable acceptance criteria), 5-second spec completeness checklist, and cross-session `问题清单.md` / `ISSUES.md` handoff template.
  - `references/guardrails.md` with an anti-rationalization table and evidence-before-completion verification tiers by artifact type.
- **3-tier complexity routing (`S` / `M` / `L`)** in `SKILL.md` so clear single-step edits run immediately, existing-repo tweaks use lightweight Delta plans, and ambiguous builds go through the full 95% gate and decomposition.
- **Project rules ("constitution") scan** in Phase 0 (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `CONTRIBUTING.md`, `README.md`) before asking clarifying questions.
- **Cross-session handoff state + English trigger routing** and backup memory preservation in `install.sh` / `install.ps1` (preserving non-empty `data/success_memory.json` across managed reinstalls).

### Changed
- Streamlined `SKILL.md` to stay lean while keeping full decision rules and pointing heavy templates/guardrails to `references/`.
- Updated `README.md`, `README.zh-CN.md`, and `SECURITY.md` for `1.2.0` (including credit to the 7 workflow patterns borrowed and what Lodestar deliberately skips).

## [1.1.0] - 2026-12-20

### Added
- **Interactive showcase site** at `docs/site/index.html`, published to an online link and wired into the GitHub About → Website field. Shows the three-phase flow, platform matrix and copy-paste install commands.
- `AGENT_SETUP.md` — an install guide written specifically for agents: how to detect paths, per-platform install locations, verification steps.
- `install.sh` / `install.ps1` — one-command installers with auto-detection, managed-install markers, backup-on-reinstall, `__pycache__` stripping and verification.
- `skill_paths.py --install-targets` — emits every platform's canonical skills directory plus detected existing ones.
- Support for **DeepSeek Harness** (`~/.dsh/skills`, `<project>/.dsh/skills`) and corrected platform paths per official 2026-12 docs.

### Changed
- Codex path corrected to `~/.agents/skills` (per current official docs; `~/.codex/skills` is deprecated).
- Gemini CLI path corrected to `~/.gemini/skills`; Antigravity global stays `~/.gemini/config/skills`.
- README (en + zh) updated with the website link, expanded platform table and one-command install.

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
