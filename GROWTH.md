# Growth & Star Strategy

This is an honest, no-gimmick plan for growing Lodestar. **No bought stars, no vote rings, no fake engagement.** Read the "why it works" column — each tactic maps to a real discovery path.

## First principles

A GitHub star happens when someone: **discovers** the repo → **understands it in 10 seconds** → **believes it works** → **feels it's worth coming back to**. Optimize that funnel, not a vanity metric.

Research across high-star agent/engineering repos (Superpowers, addyosmani/agent-skills, mgechev/skills-best-practices) converges on the same levers:

1. **The README is the product** for a repo this size. Honesty over marketing; show, don't claim.
2. **Description = routing signal.** For agent skills, the frontmatter `description` is literally how an agent decides to load you. Write *when to use*, with concrete trigger keywords.
3. **Compatibility declared.** List exactly which agents/platforms work. This is the single biggest trust-builder for a cross-platform tool.
4. **Lower the activation energy.** Copy-paste quick start, zero hard dependencies, auto-detection. Every removed setup step converts more readers into users → stars.
5. **Evidence of real use.** A short "before/after" or a real walkthrough beats adjectives.

## Tactics, ranked by leverage

| # | Tactic | Why it works | Effort |
|---|---|---|---|
| 1 | **A 30-second demo GIF** in README: type a vague ask → watch the 3 phases + GitHub skill auto-install | Shows the whole value prop without reading; most-shared asset | Medium |
| 2 | **Nail the first 10 lines of README** (one-liner + 4 badges + "problem/solution") | Most visitors decide here; badges with links, CI/license first, vanity last | Low |
| 3 | **Ship a real walkthrough** (blog / 公众号 / 小红书) with the actual prompt and output | Searchable, linkable, feeds the README | Medium |
| 4 | **Cross-platform compatibility table** (already in README) | Agents are fragmented; "works with mine?" is the #1 question | Done |
| 5 | **Publish to skill registries** (skills.sh, awesome-agent-skills lists, Vercel open-skills) | These are the app stores of the agent era; distribution > ads | Low |
| 6 | **Multi-language README** (en + zh-CN done; add ja/ko if traction) | Doubles reachable audience | Low |
| 7 | **Post where builders are**: Hacker News (Show HN), Reddit r/LocalLLaMA & r/programming, 掘金/V2EX, X | Cold-start distribution; lead with the insight, not the link | Low |
| 8 | **Fast, human issue responses** | Early contributors become maintainers; community health is visible | Ongoing |
| 9 | **A tiny verification tool** (e.g. `skillgrade`-style score for a SKILL.md) as a sibling repo | Useful standalone → backlinks + authority | Medium |
| 10 | **Consistent changelog** with real highlights | Signals "maintained", which is a star prerequisite | Ongoing |

## Launch sequence (first 2 weeks)

1. **Day 0** — Repo live with: README (en+zh), demo GIF, MIT, topics (`agent-skills`, `ai-agent`, `developer-tools`, `prompt-engineering`, `llm`, `claude-code`, `cursor`).
2. **Day 1** — Show HN + one Reddit post + one 公众号 article. Lead with the insight: *"An agent should ask before it codes — here's a 95%-confidence gate as an installable skill."*
3. **Day 2–3** — Submit to skills.sh / awesome lists. Reply to every comment.
4. **Day 4–7** — Add the walkthrough blog; link it from README. Ask the first 10 users for one-line feedback, quote it (with permission) in README.
5. **Week 2** — Ship one small improvement from feedback; update CHANGELOG. Momentum compounds.

## Anti-patterns (do NOT)

- ❌ Buy stars, run upvote rings, or pay for "promotion" that asks for stars — GitHub detects and downstream trust collapses.
- ❌ Badge soup with no CI/license — vanity badges before credibility badges reads as amateur.
- ❌ Marketing adjectives with no evidence ("revolutionary", "best-in-class").
- ❌ Hardcoded paths in examples — instantly breaks the "zero config" promise and kills trust.

## How to help

See [CONTRIBUTING.md](CONTRIBUTING.md). The highest-leverage contributions right now: a demo GIF, a new-agent detection rule, and a real-use walkthrough.

---

*Growth is a byproduct of being genuinely useful and easy to try. Do the second thing well and the first follows.*
