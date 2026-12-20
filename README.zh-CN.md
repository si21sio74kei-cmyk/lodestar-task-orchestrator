<div align="center">

# Lodestar · 需求澄清与技能编排引擎

**先把需求问到 95% 确定，再选对技能动手。**

给 AI 编程 Agent 用的元技能，专门治“刚说半句话就急着写代码”。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-green.svg)](#支持的-agent)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) · 简体中文 · [在线演示页](https://lodestar-agent-skill.app.workbuddy.host/?sharecode=NWWD2VJKTV)

</div>

<p align="center">
  <img src="docs/compare.svg" alt="同一句话，两种结果：没有 Lodestar 时 AI 直接开写、反复返工；有 Lodestar 时先问到 95%、出框架确认、再自动调技能。" width="100%">
</p>

---

想先看一眼三阶段流程、平台路径和安装命令，可以直接打开[在线演示页](https://lodestar-agent-skill.app.workbuddy.host/?sharecode=NWWD2VJKTV)。

## 为什么做这个

你跟 AI 说“帮我做个后台”，它常常什么都不问就开始建文件。技术栈不对、需求漏了一半、结构也得推倒重来，最后大半时间都花在反复纠正上。

每次开新对话都重新粘贴一遍“先问清楚再写代码”太烦了，所以我把这套流程整理成了一个可以直接安装的元技能。你只管丢出大致想法，它按规矩一步步推进。

## 它怎么工作

Lodestar 自己不负责硬干具体开发，而是先按复杂度分档，避免小事走重流程、大事草率开工：

- **`S`（明确单步）：** 6 个维度里至少 5 个已经清楚，跳过追问直接做，完成后跑最小验证。
- **`M`（老项目增量改动）：** 先读项目规则文件（如 `AGENTS.md`、`CLAUDE.md`），最多问 1–2 个真缺口，输出轻量 **Delta 变更方案**（新增 / 修改 / 删除 / 不碰）和关键假设，确认后执行。
- **`L`（模糊新项目 / 跨模块大需求）：** 走完整三阶段。

| 阶段 | 条件 | 做什么 |
|---|---|---|
| 1. 需求澄清 | 确定度 < 95% | 先只读项目规则文件、目录和 `问题清单.md`（或 `ISSUES.md`），每轮最多问 3 个真会改变结果的问题，按 6 个加权维度打分直到达标 95%。 |
| 2. 出框架并确认 | 确定度 >= 95% | 输出完整框架（含模块拆分与依赖顺序）、高/中影响关键假设、可验证验收标准和切片提示词，然后停下来等你确认。 |
| 3. 检索并执行 | 确认后 | 先扫本机已有技能；不够再去 GitHub 搜现成的 Agent Skill，做完安全检查再安装，按切片执行，拿真实运行证据后才报完成。 |

另外，它会在项目根目录维护一份 `问题清单.md`（项目里已有 `ISSUES.md` 则直接复用），同时记录**当前进度断点**（阶段、已确认决策、已完成/待完成、下一步动作）和**未解决卡点**。上下文满了开新对话时，新 Agent 读完就能直接从断点接着做，不用重新解释一遍，也不会反复追问。

## 几个实用设计

- **确定度有量化门槛。** 用 6 个加权维度算总分，到 95% 才放行，不靠感觉拍板。
- **本机技能优先。** 自动扫描你电脑上已经装好的技能，按名字去重、按匹配度排序，分成 `core`、`support`、`backup` 三层。
- **GitHub 安装前有安全审查。** 检查 frontmatter、危险命令、路径穿越、软链和文件体积，支持先用 `--dry-run` 预检。
- **不写死路径。** 自动探测 Windows、macOS、Linux 上各平台真实存在的目录，不让你克隆完先改代码。
- **零强依赖。** 没有 `requests` 会自动切到 Python 标准库 `urllib`，Python 3.8+ 就能跑。
- **带匹配记忆。** 历次验证有效的技能组合会记在 `data/success_memory.json`（仓库默认为空），后续匹配会自动适当加权。

## 支持的 Agent

自动探测以下目录（路径按 2026-12 各平台官方文档核对）：

| Agent | 用户级 | 项目级 |
|---|---|---|
| WorkBuddy | `~/.workbuddy/skills` | `<项目>/.workbuddy/skills` |
| Claude Code | `~/.claude/skills` | `<项目>/.claude/skills` |
| Gemini CLI | `~/.gemini/skills` | `<项目>/.gemini/skills` |
| Google Antigravity | `~/.gemini/config/skills` | `<项目>/.agents/skills` |
| OpenAI Codex | `~/.agents/skills` | `<项目>/.agents/skills` |
| Cursor | `~/.cursor/skills` | `<项目>/.cursor/skills` |
| OpenCode | `~/.config/opencode/skills` | `<项目>/.opencode/skills` |
| DeepSeek Harness | `~/.dsh/skills` | `<项目>/.dsh/skills` |
| Agent Skills 通用标准 | `~/.agents/skills` | `<项目>/.agents/skills` |

`.agents/skills/` 是目前最接近通用的目录标准，Codex、Cursor、OpenCode、DeepSeek Harness 和 Antigravity 都会读它，放一份就能覆盖大部分平台；Claude Code 和 WorkBuddy 需要放进各自目录。

也可以用环境变量覆盖默认探测：`LODESTAR_SKILLS_HOME`、`LODESTAR_SKILLS_PROJECT`、`LODESTAR_HOME`。运行 `python scripts/skill_paths.py --install-targets` 可以直接看到本机对应的目标路径。

## 快速开始

### 1. 安装

```bash
git clone https://github.com/si21sio74kei-cmyk/lodestar-task-orchestrator.git
cd lodestar-task-orchestrator
bash install.sh            # macOS / Linux / Git Bash
# .\install.ps1            # Windows PowerShell
# bash install.sh --dry-run  # 先预览安装路径，不写入文件
# bash install.sh --project  # 装到当前项目目录，而不是用户级
```

也可以直接把整个文件夹复制到上面表格里对应的技能目录。

### 2. 自检环境

```bash
python scripts/skill_paths.py
python scripts/skill_paths.py --install-targets
python scripts/scan_skills.py --health .
```

如果你打算把仓库直接丢给 Agent 让它自己装，可以让它读 [AGENT_SETUP.md](AGENT_SETUP.md)，里面把探测命令、各平台目录和验证步骤都写好了。

### 3. 开始用

引用本技能，或者直接发一个还不太成熟的想法：

> "用 Lodestar 帮我做一个校园活动报名系统"

它会先看你的项目目录，再分轮提问、出方案等你拍板，确认后再去调对应的技能。

## 常用脚本命令

```bash
python scripts/scan_skills.py --project . --match "做一个 React 落地页" --json
python scripts/scan_skills.py --decompose "做网站并加登录，然后部署" --json
python scripts/scan_skills.py --profile --project . --json
python scripts/scan_skills.py --health my-skill
python scripts/skill_paths.py

python scripts/github_skill.py search "frontend design system" --limit 10
python scripts/github_skill.py inspect owner/repo
python scripts/github_skill.py install owner/repo --skill skills/foo --dry-run
python scripts/github_skill.py install owner/repo --skill skills/foo --name my-foo
```

## 目录结构

```text
Lodestar/
├── SKILL.md                    # 精简核心调度规则（Agent 优先读这个）
├── references/
│   ├── templates.md            # Delta / 完整框架 / 自检 / 断点续接模板（按需加载）
│   └── guardrails.md           # 反偷懒借口表与证据验证分级（按需加载）
├── AGENT_SETUP.md              # 给 Agent 读的安装指南
├── README.md / README.zh-CN.md # 中英文说明
├── install.sh / install.ps1    # 自动探测路径的安装脚本
├── scripts/
│   ├── skill_paths.py          # 跨平台技能目录探测与 --install-targets
│   ├── scan_skills.py          # 扫描、项目画像、匹配、记忆和健康体检
│   └── github_skill.py         # GitHub 搜索、安全审查和安装
├── data/
│   └── success_memory.json     # 成功匹配记忆（仓库默认为空）
├── docs/site/index.html        # 单文件官网展示页
├── LICENSE                     # MIT
├── CONTRIBUTING.md
├── CHANGELOG.md
├── SECURITY.md
├── GROWTH.md
└── .gitignore
```

## 博采众长，但保持克制

Lodestar 吸收了几个高星 Agent 工作流项目里各自最实用的一条机制，同时保持单技能、零强依赖、装完即用：

- **完成前拿证据**（参考 `obra/superpowers`）：没跑命令/测试并看到真实输出，不准说「已完成」。
- **反偷懒借口表**（参考 `addyosmani/agent-skills`）：提前堵住 AI 跳过提问、检查和本地扫描的常见借口。
- **按复杂度分档**（参考 `bmad-code-org/BMAD-METHOD`）：小改动走快车道，大项目才展开完整方案与拆分。
- **老项目增量 Delta**（参考 `Fission-AI/OpenSpec`）：改现有项目只列新增、修改、删除和不碰范围。
- **项目规则优先读取**（参考 `github/spec-kit`）：规划前先读仓库里已有的 `AGENTS.md` / `CLAUDE.md` / `.cursorrules`。
- **大项目拆分与依赖排序**（参考 `piercelamb/deep-project`）：按依赖先后切片推进，避免上下文爆掉。
- **显式假设与可证伪验收**（参考 `dannwaneri/spec-writer`）：高/中影响猜测单列出来方便你几秒纠错。

刻意没抄的东西：重型多角色扮演团队、强制 Node CLI，以及改个小地方也得建一堆模板目录。

## 设计思路

- **frontmatter 描述写“什么时候用”。** Agent 靠 `description` 决定是否加载技能，比堆砌功能介绍更管用。
- **主文件保持精简。** `SKILL.md` 只保留流程和判断规则，扫描、打分和下载逻辑放进 Python 脚本。
- **规则尽量可衡量。** “6 个维度加权 ≥ 95%”比“拿不准时再问”执行起来稳定得多。
- **环境不支持时诚实降级。** 没装 `requests`、断网或没授权时直接说明或走标准库兜底，不假装成功。

## 不适合的场景

- 目标已经很明确的单步小任务（比如“把这个 PDF 转成 Word”），直接做就行。
- 不替你做决定：阶段 2 一定会停下来等你确认。
- 工具或网络不通时不会硬编结果。

## 参与贡献

欢迎提 Issue、补充新 Agent 的路径规则、优化匹配权重或贡献其他语言翻译，具体见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 关于

我是个高三学生，平时用 AI 写东西总被它急着开干折磨，就顺手把自己的提问清单整理成了这个技能。

## 许可

[MIT](LICENSE)，可以自由使用、修改和分发。

---

<div align="center">
如果 Lodestar 帮你少返工几次、省下反复纠正 AI 的时间，欢迎点个 Star。
</div>
