<div align="center">

# Lodestar

**Clarify requirements to 95%, then pick the right skills and run.**

A small meta-skill for AI coding agents. It keeps an agent from writing code before it knows what you actually want.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-green.svg)](#supported-agents)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) · [简体中文](README.zh-CN.md) · [Live site](https://lodestar-agent-skill.app.workbuddy.host/?sharecode=NWWD2VJKTV)

</div>

<p align="center">
  <img src="docs/compare.svg" alt="Same prompt, two outcomes: without Lodestar the agent codes immediately and reworks; with Lodestar it clarifies to 95%, confirms a plan, then dispatches skills." width="100%">
</p>

---

If you want a quick visual overview of the three stages, supported paths, and install commands, check the [live site](https://lodestar-agent-skill.app.workbuddy.host/?sharecode=NWWD2VJKTV).

## Why I built this

When you tell a coding agent "build me a dashboard," it usually starts writing files right away. Wrong stack, missing requirements, no real plan. You end up spending the next hour fixing assumptions it never asked about.

I got tired of pasting the same "ask me questions before coding" instructions into every new chat, so I packaged that workflow into a single installable skill.

## How it works

Lodestar first routes the request by complexity so it doesn't waste time on trivial edits or under-plan big builds:

- **`S` (clear single step):** At least 5 of 6 readiness dimensions are already clear. Skip questions, do the task, and run a minimal check.
- **`M` (change in an existing repo):** Read existing project rules first (`AGENTS.md`, `CLAUDE.md`, etc.), ask 1-2 focused questions, output a lightweight **Delta plan** (add / modify / delete / untouched) plus explicit assumptions, pause for approval, execute, and verify.
- **`L` (ambiguous new project or cross-module build):** Run all three fixed stages below.

| Stage | Gate | What happens |
|---|---|---|
| 1. Clarify | < 95% | Reads project rule files, workspace context, and `问题清单.md` (or `ISSUES.md`), then asks up to 3 focused questions per round until a 6-dimension weighted score reaches at least 95%. |
| 2. Plan and confirm | >= 95% | Outputs a framework (or Delta plan for brownfield edits) with dependency order, high/medium-impact assumptions, verifiable acceptance criteria, and slice-by-slice prompts, then pauses for approval. |
| 3. Search and run | Approved | Scans local skill folders first. If nothing fits, searches GitHub for Agent Skills, runs a safety check, installs them, executes slice by slice, and requires real verification evidence before claiming done. |

It also keeps a handoff and issue log in `问题清单.md` (or reuses an existing `ISSUES.md`) at the project root: current stage, approved decisions, done/remaining checklist, exact next step, and unresolved blockers. When a context window fills up and you open a fresh chat, the next agent reads that file and picks up where you left off instead of re-asking answered questions.

## What makes it practical

- **Scored readiness gate.** Six weighted dimensions decide whether the task hits 95%, instead of relying on a vague "sounds clear."
- **Local-first skill lookup.** Scans the skill directories installed on your machine, deduplicates by name, ranks matches, and groups them into `core`, `support`, and `backup`.
- **Basic safety checks before installing from GitHub.** Inspects `SKILL.md` frontmatter, dangerous shell patterns, path traversal, symlinks, and file sizes. Supports `--dry-run`.
- **No hardcoded user paths.** Probes each client's standard folders across Windows, macOS, and Linux, and only scans directories that actually exist.
- **Runs without extra packages.** Uses Python 3.8+ standard library (`urllib`) automatically when `requests` isn't installed.
- **Lightweight match history.** Stores successful task-to-skill pairings in `data/success_memory.json` (empty by default) and nudges future rankings.

## Supported agents

Lodestar auto-detects these folders (verified against official docs as of 2026-12):

| Agent | User-level | Project-level |
|---|---|---|
| WorkBuddy | `~/.workbuddy/skills` | `<project>/.workbuddy/skills` |
| Claude Code | `~/.claude/skills` | `<project>/.claude/skills` |
| Gemini CLI | `~/.gemini/skills` | `<project>/.gemini/skills` |
| Google Antigravity | `~/.gemini/config/skills` | `<project>/.agents/skills` |
| OpenAI Codex | `~/.agents/skills` | `<project>/.agents/skills` |
| Cursor | `~/.cursor/skills` | `<project>/.cursor/skills` |
| OpenCode | `~/.config/opencode/skills` | `<project>/.opencode/skills` |
| DeepSeek Harness | `~/.dsh/skills` | `<project>/.dsh/skills` |
| Agent Skills standard | `~/.agents/skills` | `<project>/.agents/skills` |

`.agents/skills/` is shared by Codex, Cursor, OpenCode, DeepSeek Harness, and Antigravity, so one copy there covers most clients. Claude Code and WorkBuddy expect their own folders.

You can override detection with `LODESTAR_SKILLS_HOME`, `LODESTAR_SKILLS_PROJECT`, or `LODESTAR_HOME`. Run `python scripts/skill_paths.py --install-targets` to print all paths for your machine.

## Quick start

### 1. Install

```bash
git clone https://github.com/si21sio74kei-cmyk/lodestar-task-orchestrator.git
cd lodestar-task-orchestrator
bash install.sh            # macOS / Linux / Git Bash
# .\install.ps1            # Windows PowerShell
# bash install.sh --dry-run  # preview target path without writing
# bash install.sh --project  # install to the current project instead
```

You can also copy this folder manually into your agent's skill directory from the table above.

### 2. Check detection

```bash
python scripts/skill_paths.py
python scripts/skill_paths.py --install-targets
python scripts/scan_skills.py --health .
```

If you want your agent to handle installation, point it to [AGENT_SETUP.md](AGENT_SETUP.md). That file spells out detection, destination folders, and verification steps directly for agents.

### 3. Use it

Mention the skill or prompt your agent with something rough, for example:

> "Use Lodestar to build a campus event sign-up site."
> （中文触发示例："用 Lodestar 帮我做一个校园活动报名系统"）

It will inspect your workspace, ask up to 3 questions at a time, draft a plan, wait for confirmation, and then dispatch matching skills.

## Script commands

```bash
python scripts/scan_skills.py --project . --match "make a React landing page" --json
python scripts/scan_skills.py --decompose "build a site and add login, then deploy" --json
python scripts/scan_skills.py --profile --project . --json
python scripts/scan_skills.py --health my-skill
python scripts/skill_paths.py

python scripts/github_skill.py search "frontend design system" --limit 10
python scripts/github_skill.py inspect owner/repo
python scripts/github_skill.py install owner/repo --skill skills/foo --dry-run
python scripts/github_skill.py install owner/repo --skill skills/foo --name my-foo
```

## Repository layout

```text
Lodestar/
├── SKILL.md                    # Core routing and orchestration rules (kept lean)
├── references/
│   ├── templates.md            # Delta, full framework, spec check, and handoff templates
│   └── guardrails.md           # Anti-rationalization table and verification standards
├── AGENT_SETUP.md              # Install instructions written for agents
├── README.md / README.zh-CN.md # English and Chinese docs
├── install.sh / install.ps1    # Auto-detecting install scripts
├── scripts/
│   ├── skill_paths.py          # Cross-platform directory detection + --install-targets
│   ├── scan_skills.py          # Scan, profile, match, memory, and health check
│   └── github_skill.py         # GitHub search, safety audit, and install
├── data/
│   └── success_memory.json     # Local match history (ships empty)
├── docs/site/index.html        # Static landing page
├── LICENSE                     # MIT
├── CONTRIBUTING.md
├── CHANGELOG.md
├── SECURITY.md
├── GROWTH.md
└── .gitignore
```

## What Lodestar borrows (and what it skips)

Version 1.2 combines the single sharpest idea from several well-known agent-workflow repos while staying a single installable skill with zero required packages:

- **Evidence before completion** (`obra/superpowers`): no "done" without real command/test output or an honest note on what couldn't be verified.
- **Anti-rationalization table** (`addyosmani/agent-skills`): blocks common excuses agents invent to skip questions, checks, or local skill scanning.
- **Complexity-based routing** (`bmad-code-org/BMAD-METHOD`): small clear tasks skip ceremony; big ambiguous builds get full scoping.
- **Delta specs for existing repos** (`Fission-AI/OpenSpec`): incremental add/modify/delete/untouched plans instead of rewriting giant greenfield PRDs.
- **Project rules first + completeness check** (`github/spec-kit`): reads existing `AGENTS.md` / `CLAUDE.md` / `.cursorrules` before planning.
- **Module splitting & dependency order** (`piercelamb/deep-project`): breaks oversized ideas into ordered slices to avoid overflowing context.
- **Explicit assumptions & falsifiable criteria** (`dannwaneri/spec-writer`): lists high/medium-impact guesses upfront so you can catch mistakes in seconds.

Deliberately skipped: multi-persona role-play armies, mandatory Node CLIs, and heavy boilerplate directories for small changes.

## Design notes

- **Trigger-focused description.** Frontmatter `description` focuses on when to load the skill, since that is what agents read for routing.
- **Keep `SKILL.md` lean.** Decision rules stay in `SKILL.md`; parsing, ranking, and network logic live in Python scripts.
- **Explicit thresholds.** "95% across 6 weighted dimensions" is easier for a model to follow consistently than "ask if unsure."
- **Graceful fallbacks.** Missing `requests`, connectors, or network access fall back cleanly instead of pretending something succeeded.

## Non-goals

- Simple one-step tasks that are already clear ("convert this PDF to Word"). Just run them directly.
- Replacing user approval. Stage 2 always pauses before editing files or installing skills.
- Hiding failures when a tool, network, or permission is blocked.

## Contributing

Bug reports, path rules for new agents, better match scoring, and translations are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## About

I'm a high school senior who got tired of coding agents jumping straight into files before asking the right questions, so I turned my checklist into an installable skill.

## License

[MIT](LICENSE).

---

<div align="center">
If Lodestar saves you from redoing a poorly scoped agent run, a star on GitHub helps others find it.
</div>
