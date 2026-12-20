# Contributing to Lodestar

Thanks for helping make agents clarifying-before-coding the default. 🎯

## Ground rules

- **Be specific, show evidence.** "Support Agent X" should name the real skill directory and how you verified detection.
- **No hardcoded paths.** Every path must come from `scripts/skill_paths.py` detection or an env var. This is the project's core promise.
- **Skills are instructions for LLMs, not docs for humans.** Keep `SKILL.md` decision-focused; push detail into scripts/references.
- **Description says *when*, not *what*.** The frontmatter `description` is the routing signal. Include concrete trigger keywords.

## Easy ways to contribute

| Type | How |
|---|---|
| 🐛 Bug report | Open an issue with: agent + OS, `python scripts/skill_paths.py` output, what you expected vs got |
| 🧩 New agent support | Add a candidate path to `USER_SKILL_CANDIDATES` / `PROJECT_SKILL_CANDIDATES` in `skill_paths.py`, add a test, update the README table |
| 🔍 Better matching | Tune `SIGNAL_RULES` / `DOMAIN_TERMS` / `SYNONYM_GROUPS` in `scan_skills.py`, include before/after match results |
| 🌍 Translation | Add `README.<lang>.md`, link it from the README header |
| 📝 Docs | Clearer quick-start, real walkthroughs, screenshots |

## Dev setup

```bash
git clone <your-fork>
cd Lodestar
python -m py_compile scripts/*.py
python scripts/skill_paths.py
python scripts/scan_skills.py --json
```

No third-party packages required. `requests` is optional (stdlib fallback kicks in).

## Pull request checklist

- [ ] Scripts compile: `python -m py_compile scripts/*.py`
- [ ] Skill self-check passes: `python scripts/skill_paths.py`
- [ ] No absolute user paths, usernames, or private project names committed
- [ ] README / CHANGELOG updated if behavior changed
- [ ] Tests (if any) pass

## Code of conduct

Be respectful and constructive. Assume good intent. Critique ideas, not people.

By contributing you agree your work is licensed under [MIT](LICENSE).
