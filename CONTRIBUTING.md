# Contributing to Lodestar

Thanks for helping make "clarify before coding" the default workflow for AI agents.

## Ground rules

- **Be specific and show evidence.** When adding support for an agent, include its real skill directory and how you verified detection.
- **No hardcoded user paths.** Every path should come from `scripts/skill_paths.py` detection or an environment variable.
- **Remember who reads `SKILL.md`.** Agents execute it, so keep decision rules crisp and push heavy logic into scripts.
- **Write trigger-focused descriptions.** The frontmatter `description` tells an agent *when* to load a skill, not just what it is.

## Ways to contribute

| Type | What to include |
|---|---|
| Bug report | Your agent and OS, the output of `python scripts/skill_paths.py`, and expected vs. actual behavior |
| New agent support | Candidate paths in `USER_SKILL_CANDIDATES` / `PROJECT_SKILL_CANDIDATES` inside `skill_paths.py`, plus README table updates |
| Matching tweaks | Edits to `SIGNAL_RULES`, `DOMAIN_TERMS`, or `SYNONYM_GROUPS` in `scan_skills.py`, with before/after match results |
| Translations | A new `README.<lang>.md` linked from the README header |
| Docs and examples | Clearer setup notes, real prompts, or walkthrough screenshots |

## Local setup

```bash
git clone <your-fork>
cd Lodestar
python -m py_compile scripts/*.py
python scripts/skill_paths.py
python scripts/scan_skills.py --json
```

No third-party packages are required; `requests` is optional and falls back to Python's standard library.

## Pull request checklist

- [ ] Scripts compile with `python -m py_compile scripts/*.py`
- [ ] Path check passes with `python scripts/skill_paths.py`
- [ ] No absolute personal paths, usernames, or private project names committed
- [ ] `README.md` / `README.zh-CN.md` / `CHANGELOG.md` updated if behavior changed
- [ ] Relevant tests (if any) pass

## Code of conduct

Keep feedback respectful and concrete. Focus on ideas and code rather than people.

By contributing, you agree that your work is licensed under [MIT](LICENSE).
