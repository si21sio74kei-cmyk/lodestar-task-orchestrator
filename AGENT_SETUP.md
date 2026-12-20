# Installing Lodestar — for AI Agents

> **For AI Agents:** The user wants Lodestar installed. Follow the detection step below instead of guessing paths. All paths are relative to `~` (works on Windows, macOS, and Linux). Resolve `~` yourself rather than asking the user for an absolute path.

## 0. Understand the goal

Lodestar is a single skill folder. "Installing" = **copying this folder** (the one containing
`SKILL.md`) into the correct skills directory. The folder must be named
`lodestar-task-orchestrator` so the `name` frontmatter matches the folder name.

## 1. Detect the right path (do this first)

Run the bundled detector from inside the repo:

```bash
python scripts/skill_paths.py --install-targets
```

It prints:
- `detected_existing` — skill libraries that **already exist** on this machine
- `user_standard` — the canonical path for every supported platform
- `recommended_default` — the best single target

**Decision rule:**
1. If the human named a platform (e.g. "install for Claude Code"), use that platform's
   `user_standard` path.
2. Otherwise, if `detected_existing` is non-empty, prefer the first existing user-level
   path (not a `plugins`/`builtin` one).
3. Otherwise use `recommended_default` (usually `~/.agents/skills`, the universal standard).

## 2. Platform path reference (2026-12, official docs)

| Platform | User-level (global) | Project-level | Notes |
|---|---|---|---|
| **WorkBuddy** | `~/.workbuddy/skills/` | `<project>/.workbuddy/skills/` | — |
| **Claude Code** | `~/.claude/skills/` | `<project>/.claude/skills/` | Official does **not** read `.agents/skills/` |
| **Gemini CLI** | `~/.gemini/skills/` | `<project>/.gemini/skills/` | Need `experimental.skills: true` in `~/.gemini/settings.json` |
| **Google Antigravity** | `~/.gemini/config/skills/` | `<project>/.agents/skills/` | App+CLI shared global path; scans one level deep |
| **OpenAI Codex** | `~/.agents/skills/` | `<project>/.agents/skills/` | `~/.codex/skills` is deprecated; use `.agents/skills` |
| **Cursor** | `~/.cursor/skills/` | `<project>/.cursor/skills/` | Also reads `.agents/skills/` |
| **OpenCode** | `~/.config/opencode/skills/` | `<project>/.opencode/skills/` | Also reads `.claude/` and `.agents/` |
| **DeepSeek Harness** | `~/.dsh/skills/` | `<project>/.dsh/skills/` | Also reads `.agents/skills`; rank 400/500 |
| **Universal (most clients)** | `~/.agents/skills/` | `<project>/.agents/skills/` | One copy covers Codex/Cursor/OpenCode/DSH/Antigravity |

> **Note:** `.agents/skills/` is the closest thing to a shared standard right now. Codex, Cursor, OpenCode, DSH, and Antigravity all scan it. Claude Code and WorkBuddy need their own folders. If you're unsure which client the user runs, install to `~/.agents/skills/` plus their specific folder.

## 3. Install (copy, don't move)

Replace `<TARGET>` with the path from step 1. Keep the folder name
`lodestar-task-orchestrator`.

```bash
# macOS / Linux / Git Bash
TARGET="$HOME/.agents/skills"   # example — use detected path
mkdir -p "$TARGET"
cp -R . "$TARGET/lodestar-task-orchestrator"
# clean compiled caches (a .pyc embeds the builder's absolute path)
find "$TARGET/lodestar-task-orchestrator" -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
```

PowerShell (Windows):
```powershell
$Target = Join-Path $HOME ".agents\skills"   # example — use detected path
New-Item -ItemType Directory -Force -Path $Target | Out-Null
Copy-Item -Recurse -Force . (Join-Path $Target "lodestar-task-orchestrator")
Get-ChildItem -Recurse -Directory -Filter __pycache__ (Join-Path $Target "lodestar-task-orchestrator") | Remove-Item -Recurse -Force
```

If the destination already exists and was edited by the user, **do not overwrite** —
back it up first (`lodestar-task-orchestrator.bak`) or ask.

## 4. Verify (must pass before you report success)

```bash
cd "$TARGET/lodestar-task-orchestrator"
python -m py_compile scripts/*.py
python scripts/skill_paths.py
python scripts/scan_skills.py --health .
```

All three must succeed. Then confirm the platform sees it:
- Claude Code: `/skills` lists `lodestar-task-orchestrator`
- Gemini CLI / Antigravity: `/skills` shows it (confirm trusted folder / `experimental.skills`)
- Codex: `/skills` or `$lodestar-task-orchestrator`
- OpenCode: it appears in the `skill` tool list
- DSH: catalog lists it (check `~/.dsh/skills` rank)

## 5. Report back

Tell the human:
- which path(s) you installed to and why,
- the verification result,
- how to invoke it (e.g. `@lodestar-task-orchestrator` or say "用 Lodestar 帮我做…"),
- that they may need to restart the agent for skill discovery.

## Troubleshooting

- **Skill not listed** → folder must be directly under `skills/` (one level deep), folder
  name must equal `name` in frontmatter, `SKILL.md` must be uppercase.
- **Windows `python3` fails (exit 9009)** → use `python`; Lodestar's scripts already use
  `sys.executable` internally.
- **Symlink installs** → if you link `.claude/skills` → `.agents/skills`, ensure git
  preserves symlinks (`core.symlinks=true`); otherwise copy instead.
- **"No skills found"** → on Gemini CLI set `experimental.skills: true`; on Antigravity
  make sure the folder is one level under `skills/` or registered in `skills.json`.
