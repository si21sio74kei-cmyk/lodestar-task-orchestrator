<div align="center">

# Lodestar · 需求澄清与技能编排引擎

**一个模糊的想法进去，一份清晰的方案 + 自动选好的技能出来。**

*给 AI 编程助手的"北极星"：先问到 95% 确定，再自动调度真正能干活的技能。*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)

[English](README.md) · 简体中文 · **[🌐 可视化官网](https://lodestar-agent-skill.app.workbuddy.host/?sharecode=NWWD2VJKTV)**

</div>

---

> **🌐 看它如何工作：** [lodestar-agent-skill.app.workbuddy.host](https://lodestar-agent-skill.app.workbuddy.host/?sharecode=NWWD2VJKTV) —— 可交互展示三阶段流程、平台矩阵和安装命令。

## 它解决什么问题

你对 AI 说"帮我做个后台管理系统"，它立刻开写——技术栈不对、范围不清、没有计划，你花一小时反复纠正。

真正好用的 Agent 不是"接到指令就干"，而是**先问对问题 → 再选对工具 → 最后验证结果**。这套行为通常藏在你得反复重写的提示词里。

**Lodestar 把这套行为打包成一个可安装的元技能。** 你只要把想法说一次，剩下的它来。

## 它做什么

Lodestar 是**调度层**，不是又一个干活的。它严格按三个阶段推进，顺序不可颠倒：

| 阶段 | 把握度 | 发生什么 |
|---|---|---|
| **1 · 需求澄清** | < 95% | 先只读扫描你的项目和 `问题清单.md`，然后每轮最多问 3 个"真会影响结果"的问题，直到 6 个加权维度打分 **≥95% 确定** |
| **2 · 出框架并确认** | ≥ 95% | 输出完整项目框架（功能、结构、布局、约束、验收标准）+ 可直接复制的分步提示词，然后**暂停**等你说"开始" |
| **3 · 检索与部署** | 已确认 | 先扫你本地的全部技能；不够就去 GitHub 搜现成 Agent Skill，**安全审查**后部署、加载、执行、验证，并写下记忆 |

外加一个跨会话的 **`问题清单.md` 问题追踪**：新对话先读、解决就删、结束写入——上下文断了也不用重新解释一遍。

## 为什么不一样

- 🧭 **确定度是数字，不是感觉** —— 6 维加权打分，明确的 ≥95% 门槛，杜绝"差不多就开干"。
- 🔍 **本地优先的技能发现** —— 扫描你机器上所有已装技能，按名字去重，按加权匹配排序，分 `core / support / backup` 三层。
- 🛡️ **安全的 GitHub 技能安装** —— 搜索、查看、**审查**（frontmatter、危险命令、路径穿越、体积）之后才部署，支持 `--dry-run` 只看不装。
- 🌐 **零硬编码路径** —— 自动探测"你的" Agent 把技能放在哪。Windows / macOS / Linux 通吃，无需"使用前先改路径"。
- 🪶 **零强依赖** —— 没有 `requests` 也能用标准库跑，Python 3.8+ 即可。
- 🧠 **自我积累** —— 记录哪些技能在什么任务上成功过，悄悄加权到未来的匹配里。

## 支持的 Agent

自动探测以下技能目录（只扫描真实存在的），路径以各平台 2026-12 官方文档为准：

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

> **关键事实**：`.agents/skills/` 是最接近通用标准的位置——Codex、Cursor、OpenCode、DeepSeek Harness、Antigravity 都认它，放一份就能覆盖大多数平台。Claude Code 和 WorkBuddy 需要各自的目录。

可用环境变量覆盖：`LODESTAR_SKILLS_HOME`、`LODESTAR_SKILLS_PROJECT`、`LODESTAR_HOME`。用 `python scripts/skill_paths.py --install-targets` 查询所有标准路径。

## 快速开始

**1. 安装** —— 一行命令，自动探测你的 Agent 技能目录：

```bash
git clone https://github.com/si21sio74kei-cmyk/lodestar-task-orchestrator.git
cd lodestar-task-orchestrator
bash install.sh            # macOS / Linux / Git Bash
# .\install.ps1            # Windows PowerShell
# bash install.sh --project  # 装到项目级而非用户级
```

也可以手动把文件夹复制到上表对应的技能目录。

**2. 自检**（打印探测到的技能库）：

```bash
python scripts/skill_paths.py
python scripts/skill_paths.py --install-targets   # 显示每个平台该装到哪
python scripts/scan_skills.py --health .
```

**要把仓库丢给 Agent 自己装？** 让它读 [AGENT_SETUP.md](AGENT_SETUP.md)——里面写清了如何探测路径、每个平台装到哪、如何验证，它不会瞎猜你的电脑路径。

**3. 使用** —— @ 本技能，或直接说：

> "用 Lodestar 帮我做一个校园活动报名系统"

就这样。它会先读、再问、出方案、等你确认，然后调度执行。

## 目录结构

```
Lodestar/
├── SKILL.md                    # 元技能本体（Agent 读这个）
├── scripts/
│   ├── skill_paths.py          # 跨平台技能库探测
│   ├── scan_skills.py          # 扫描 / 画像 / 匹配 / 记忆 / 体检
│   └── github_skill.py         # GitHub 技能搜索 / 审查 / 部署
├── data/
│   └── success_memory.json     # 成功经验库（初始为空）
├── LICENSE                     # MIT
├── CONTRIBUTING.md
├── CHANGELOG.md
├── SECURITY.md
└── GROWTH.md                   # 项目增长思路（含如何帮忙）
```

## 设计原则

- **描述写"何时用"，不写"是什么"** —— frontmatter 的 description 是 Agent 决定是否加载技能的路由信号。
- **渐进式披露** —— `SKILL.md` 只放决策所需，重细节放脚本和数据。
- **可执行的判定** —— "6 维 ≥95%" 胜过"除非比较重要"。
- **声明兼容性** —— 依赖环境的能力优雅降级，不在错误的环境里静默失败。

## 不做什么

- 不做已经说得清清楚楚的简单任务（"把这个 PDF 转 Word"）——直接做。
- 不替代你的判断 —— 阶段 2 永远等你确认。
- 不在网络/工具不可用时假装成功。

## 参与贡献

想法、给新 Agent 加技能探测规则、改进匹配算法、翻译——都欢迎。见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可

[MIT](LICENSE) —— 随便用、随便改、随便发。

---

<div align="center">
如果 Lodestar 帮你省下了一小时纠正 AI 的时间，点个 ⭐ 就是最好的感谢。
</div>
