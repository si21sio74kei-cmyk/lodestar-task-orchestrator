<div align="center">

# Lodestar

**One vague idea in. A fully-scoped plan and the right skills, automatically out.**

*The north star for AI coding agents — clarify to 95%, then dispatch the skills that actually get it done.*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-green.svg)](#supported-agents)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) · [简体中文](README.zh-CN.md) · **[🌐 Interactive site](https://lodestar-agent-skill.app.workbuddy.host/?sharecode=NWWD2VJKTV)**

</div>

---

> **🌐 See it in action:** [lodestar-agent-skill.app.workbuddy.host](https://lodestar-agent-skill.app.workbuddy.host/?sharecode=NWWD2VJKTV) — an interactive walkthrough of the three phases, platform matrix and install commands.

## The problem

You tell an agent *"build me a dashboard"* and it starts coding immediately — wrong stack, wrong scope, no plan. You spend an hour correcting it.

Great agents don't just *execute*. They **ask the right questions first**, then **pick the right tools**, then **verify the result**. That behavior is usually buried in a prompt you have to rewrite for every agent.

**Lodestar packages it into one installable meta-skill.** Mention a rough idea once; it does the rest.

## What it does

Lodestar is a **dispatch layer**, not another doer. It runs three irreversible phases in order:

| Phase | Confidence | What happens |
|---|---|---|
| **1 · Clarify** | < 95% | Reads your project + `问题清单.md`, then asks up to 3 sharp questions per round — only about gaps that change the outcome — until requirements hit **≥95% confidence** (scored across 6 weighted dimensions). |
| **2 · Plan & confirm** | ≥ 95% | Emits a full project framework (features, structure, layout, constraints, acceptance criteria) plus copy-paste step prompts — then **pauses** for your "go". |
| **3 · Dispatch & build** | confirmed | Scans your **local skills** first; if none fit, searches GitHub for purpose-built Agent Skills, **security-audits** them, deploys them, loads them, executes, verifies, and writes the memory trail. |

Plus a cross-session **issue tracker** (`问题清单.md`) in each project root: read on new chat, delete on fix, append on finish — so context loss never makes you re-explain.

## Why Lodestar is different

- 🧭 **Confidence is a number, not a vibe** — a 6-dimension weighted score with an explicit ≥95% gate. No " Seems good, let's go" hand-waving.
- 🔍 **Local-first skill discovery** — scans every installed skill across your agent ecosystem, dedupes by name, ranks by weighted match, tiers results `core / support / backup`.
- 🛡️ **Safe GitHub skill install** — searches, inspects, audits (frontmatter, dangerous commands, path traversal, size) and only then deploys. Dry-run supported.
- 🌐 **Zero hardcoded paths** — auto-detects where *your* agent keeps skills. Works on Windows, macOS, Linux. No "edit this path before use".
- 🪶 **Zero hard dependencies** — stdlib-only fallback; `requests` is optional. Python 3.8+.
- 🧠 **Self-improving** — records which skills succeeded for which tasks and quietly weights them into future matches.

## Supported agents

Lodestar auto-detects these skill directories (only ones that actually exist are scanned). Paths follow each platform's official docs as of 2026-12:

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

> **Key fact:** `.agents/skills/` is the closest thing to a universal standard — Codex, Cursor, OpenCode, DeepSeek Harness and Antigravity all read it. One copy there covers most platforms. Claude Code and WorkBuddy need their own folders.

Override any of it with env vars: `LODESTAR_SKILLS_HOME`, `LODESTAR_SKILLS_PROJECT`, `LODESTAR_HOME`. Query all standard paths with `python scripts/skill_paths.py --install-targets`.

## Quick start

**1. Install** — one command, auto-detects your agent's skill directory:

```bash
git clone https://github.com/si21sio74kei-cmyk/lodestar-task-orchestrator.git
cd lodestar-task-orchestrator
bash install.sh            # macOS / Linux / Git Bash
# .\install.ps1            # Windows PowerShell
# bash install.sh --project  # project-level instead of user-level
```

Or copy the folder manually to your agent's skill directory (see table above).

**2. Verify the environment** (prints detected skill libraries):

```bash
python scripts/skill_paths.py
python scripts/skill_paths.py --install-targets   # shows where to install per platform
python scripts/scan_skills.py --health .
```

**Handing this repo to an agent?** It should read [AGENT_SETUP.md](AGENT_SETUP.md) — it tells the agent exactly how to detect paths, where to install per platform, and how to verify. No guessing.

**3. Use it** — @ the skill, or just say:

> "用 Lodestar 帮我做一个校园活动报名系统"

That's it. It reads, asks, plans, waits for your go, then dispatches.

## Commands under the hood

```bash
python scripts/scan_skills.py --project . --match "make a React landing page" --json
python scripts/scan_skills.py --decompose "build a site and add login, then deploy" --json
python scripts/scan_skills.py --profile --project . --json
python scripts/scan_skills.py --health ppt-master
python scripts/skill_paths.py                       # environment self-check

python scripts/github_skill.py search "frontend design system" --limit 10
python scripts/github_skill.py inspect owner/repo
python scripts/github_skill.py install owner/repo --skill skills/foo --dry-run
python scripts/github_skill.py install owner/repo --skill skills/foo --name my-foo
```

## Repository layout

```
Lodestar/
├── SKILL.md                    # the meta-skill (agent reads this)
├── AGENT_SETUP.md              # install guide written FOR agents (paths per platform)
├── README.md / README.zh-CN.md # docs
├── install.sh / install.ps1    # one-command installers with auto-detection
├── scripts/
│   ├── skill_paths.py          # cross-platform skill-library detection + --install-targets
│   ├── scan_skills.py          # scan / profile / match / memory / health-check
│   └── github_skill.py         # GitHub skill search / audit / deploy
├── data/
│   └── success_memory.json     # success history (starts empty)
├── docs/site/index.html        # visual showcase site (GitHub About → Website)
├── LICENSE                     # MIT
├── CONTRIBUTING.md
├── CHANGELOG.md
├── SECURITY.md
├── GROWTH.md                   # how this project aims to grow (and how to help)
└── .gitignore
```

## Design notes

Lodestar follows the emerging Agent Skills conventions that matter in practice:

- **Description says *when*, not *what*** — the frontmatter `description` is the routing signal agents use to decide whether to load a skill.
- **Progressive disclosure** — `SKILL.md` stays decision-focused; heavy details live in scripts and data.
- **Executable predicates** — "≥95% across 6 dimensions" beats "unless it's important".
- **Declared compatibility** — environment-dependent capabilities fall back gracefully instead of failing silently.

## Non-goals

- Not for trivial, fully-specified tasks ("convert this PDF to Word") — just do it.
- Not a replacement for your own judgment — phase 2 always waits for your confirmation.
- Not a skill that pretends success when the network or tools are unavailable.

## Contributing

Ideas, skill-detection rules for new agents, better match heuristics, translations — all welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Be kind, be specific, show evidence.

## License

[MIT](LICENSE) — use it, fork it, ship it.

---

<div align="center">
If Lodestar saved you an hour of correcting an agent, a ⭐ is the best thank-you.
</div>
