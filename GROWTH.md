# Growth notes

These are practical, non-spammy ways to help more developers find Lodestar. No bought stars, no vote rings, and no fake engagement.

## How stars usually happen

Someone finds the repo, understands what it does in roughly 10 seconds, decides it actually solves a problem they have, and stars it to try later or keep track of it. Most of the work comes down to making those first few seconds clear:

1. **Treat the README as the front door.** Lead with the concrete problem and show the real workflow instead of marketing claims.
2. **Keep the frontmatter `description` sharp.** For agent skills, that string is how clients decide whether to load Lodestar.
3. **State exact platform compatibility.** "Does this work with my client?" is usually the first question on a cross-platform repo.
4. **Keep setup friction low.** One-command install, auto-detected paths, and zero mandatory third-party packages.
5. **Show real examples.** A short before/after or walkthrough convinces faster than adjectives.

## Practical tactics

| # | Tactic | Why it helps | Effort |
|---|---|---|---|
| 1 | Record a 30-second GIF showing a vague prompt going through all 3 phases | Lets visitors see the behavior without reading the whole README | Medium |
| 2 | Keep the top of the README tight (one-liner, core badges, problem/solution) | Most readers decide whether to scroll further right here | Low |
| 3 | Publish a real walkthrough post with actual prompts and outputs | Brings search traffic and doubles as proof of use | Medium |
| 4 | Maintain the platform compatibility table | Already in README; keep it up to date as clients evolve | Done |
| 5 | Submit to skill registries and awesome lists (skills.sh, awesome-agent-skills, etc.) | Puts the repo where people actively browse agent skills | Low |
| 6 | Maintain English and Chinese docs (add other languages only if users ask) | Reaches both communities without stretching maintenance too thin | Done |
| 7 | Share where builders hang out (Show HN, Reddit, Juejin, V2EX, X) | Lead with the workflow idea and tradeoffs, not just a link | Low |
| 8 | Reply clearly and promptly to issues | Shows the project is alive and maintained | Ongoing |
| 9 | Keep `CHANGELOG.md` updated for meaningful changes | Gives returning visitors confidence to adopt it | Ongoing |

## Early launch outline

1. **Day 0:** Clean README (EN + ZH), live site link, MIT license, and GitHub topics (`agent-skills`, `ai-agent`, `developer-tools`, `prompt-engineering`, `llm`, `claude-code`, `cursor`).
2. **Day 1:** Post on Show HN / Reddit / V2EX / Juejin with a direct framing: "Agents jump into code too fast, so I wrapped a 95% readiness gate into an installable skill."
3. **Days 2-3:** Submit to relevant skill directories and awesome lists, and answer questions as they come in.
4. **Days 4-7:** Add a walkthrough or demo GIF based on real questions from early readers.
5. **Week 2:** Ship one targeted improvement from user feedback and log it in `CHANGELOG.md`.

## Things to avoid

- Buying stars, running upvote rings, or trading fake engagement.
- Piling up vanity badges ahead of license and useful docs.
- Unbacked claims like "revolutionary" or "best-in-class."
- Leaving personal hardcoded paths inside examples.

## How to help

See [CONTRIBUTING.md](CONTRIBUTING.md). A short demo GIF, detection rules for a new client, or a real-world walkthrough would help the most right now.
