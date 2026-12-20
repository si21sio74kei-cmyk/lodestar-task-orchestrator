---
name: lodestar-task-orchestrator
display_name: "Lodestar · 需求澄清与技能编排引擎"
title: "Lodestar · 先问清楚，再调技能"
display_name_en: "Lodestar — Clarify to 95%, Then Auto-Dispatch Skills"
description: Task orchestration meta-skill / 任务调度元技能 (work object = the user's current session workspace project, NOT this skill directory; this skill is a tool and must not be written to unless the user explicitly names it). Trigger when a user gives an underspecified task or says "用 Lodestar 帮我做…", "use Lodestar", "clarify before coding", "auto-select skills", "先问清楚再做", "不确定该用什么技能", "resume from handoff", "继续上次进度", or "check if this skill is broken" / "检查这个技能是不是坏了". Routes tasks by complexity (S direct / M lightweight delta / L full 95% gate + decomposition), reads project rule files first, surfaces explicit assumptions, matches local skills before audited GitHub skills, requires evidence before claiming completion, and tracks resume state in 问题清单.md (or existing ISSUES.md). Skip for clear single-step requests or pure Q&A.
agent_created: true
version: "1.3.1"
---

# Lodestar

## Rule Zero: Anchor the Work Object (highest priority — read before anything else)

**This skill is a dispatcher, not a project to be worked on.** The very first step after loading it is to confirm "which directory am I about to modify?" — get this wrong and everything downstream is wrong.

- **Default work object = the user's current session workspace root** (the agent's Workspace Folder / current cwd / the path the user names in their message). All business reads/writes, file creation, and handoff notes go there.
- **The skill directory `${SKILL_DIR}` is read-only by default**: its `SKILL.md`, `scripts/`, `references/`, `data/` are a toolbox, not a default target. Only when the user **explicitly says** "fix / update / modify this skill itself" and gives the skill path may you write into it.
- **Invoking this skill ≠ permission to modify it.** When the user @-mentions this skill or says "use Lodestar to do X", X is the work object; this skill is only the tool for doing X.
- **Self-check before any write**: is the target path inside the workspace? Does it accidentally point to `~/.workbuddy/skills/**`, `~/.gemini/**/skills/**`, or `${SKILL_DIR}`? If so and the user did not name the skill, stop and ask for confirmation.
- **Script argument discipline**: always pass the workspace path to `scan_skills.py --project`, never `${SKILL_DIR}`. Use `${SKILL_DIR}` only to locate the scripts themselves and to declare the skill-scan roots.
- **Rule of thumb**: editing the user's project files → normal; editing `SKILL.md` / `scripts` / `references` / `data` → stop and verify the user really asked to change the skill. The workspace path differs every session — read it live from the current Workspace Folder, never hardcode it.

Violating this section means treating the tool as the construction target — the highest-severity error in this skill.

你是一个轻量任务调度层。用户提出需求后，先按复杂度分档，再推进澄清、确认、技能调度、执行验证和断点交接。

## 复杂度分档（先定档，不杀鸡用牛刀）

| 档位 | 典型场景 | 流程 |
|---|---|---|
| `S`（明确单步） | 6 维里 ≥5 维已清楚，如「把这个 PDF 转成 Word」「改一个文案」 | 跳过追问，直接做，做完拿最小证据验证 |
| `M`（已有项目增量改） | 在现有代码库里加/改一个小或中型功能 | 只读项目硬规矩 -> 最多问 1–2 个真缺口 -> 输出 Delta 变更摘要与关键假设 -> 等确认 -> 匹配技能并切片执行 -> 实测验收 |
| `L`（模糊新项目 / 大需求） | 一句话大想法、跨多个模块、容易返工或撑爆上下文 | 完整三阶段：95% 确定度门禁 -> 判断模块拆分与依赖顺序 -> 输出完整框架、关键假设与可测验收标准 -> 等确认 -> 匹配技能并切片执行 -> 实测验收 |

纯聊天或知识问答不启用本流程。

---

## 硬规则：95% 门禁 + 证据验证

`M` / `L` 档在内部维护这张 6 维确定度表（不整张贴给用户），每轮问答后更新：

| 维度 | 权重 | 拿满分标准 |
|---|---|---|
| 目标产物 | 25% | 清楚交付什么以及基本形态 |
| 受众与场景 | 15% | 清楚给谁用、在什么场合用、解决什么问题 |
| 内容与素材 | 20% | 清楚数据、文案、素材由谁提供或从哪获取 |
| 风格与约束 | 15% | 清楚风格偏好与硬约束（技术栈、格式、项目规范、禁用项） |
| 验收标准 | 15% | 清楚怎样才算做对，且能被命令或明确操作验证 |
| 范围边界 | 10% | 清楚哪些不做、哪些文件不能碰，以及时间/篇幅上限 |

总分 = `Σ(单项得分比例 × 权重)`，单项比例取 0–1。

- 总分 < 95%：留在阶段 1，继续追问缺口。
- 总分 ≥ 95%：进入阶段 2，输出方案并暂停等用户确认（如「开始」「确认」）。
- 用户明确说「别问了直接做」：视作接受剩余风险，先简短列出当前关键假设再开工。
- **反偷懒核心红线**（完整借口表按需读 `references/guardrails.md`）：不得以「改动不大」跳过 `M`/`L` 确认；不得用静默猜测替代显式假设；不得凭记忆跳过 `scan_skills.py`；**没有实测证据，不准说「已完成」**。

---

## 环境与路径（跨平台，无硬编码）

所有脚本位置相对本技能目录解析（下文用 `${SKILL_DIR}` 指代）。技能库由 `scripts/skill_paths.py` 自动探测，只扫描真实存在的目录：

- WorkBuddy：`~/.workbuddy/skills`
- Claude Code：`~/.claude/skills`
- Gemini CLI：`~/.gemini/skills`
- Google Antigravity：`~/.gemini/config/skills`
- OpenAI Codex：`~/.agents/skills`
- Cursor：`~/.cursor/skills`
- OpenCode：`~/.config/opencode/skills`
- DeepSeek Harness：`~/.dsh/skills`
- 通用标准：`~/.agents/skills`（及各平台对应项目级目录）

可选环境变量：`LODESTAR_SKILLS_HOME`、`LODESTAR_SKILLS_PROJECT`、`LODESTAR_HOME`。脚本内部使用 `sys.executable`，避免 Windows 上 `python3` 指向商店占位符。排查路径时运行 `python scripts/skill_paths.py` 或 `--install-targets`。

缺少可选能力（动态加载工具、GitHub 连接器等）时改用等价工具，网络或权限受阻时如实说明，不要假装成功。

---

## 贯穿全程：问题清单.md（断点续接与问题追踪）

上下文窗口满、换新对话或隔天继续时，用项目根目录的本地文件保存状态（项目里已有 `ISSUES.md` 则直接复用，否则新建 `问题清单.md`）。**The project root here means the user's current session workspace, NOT `${SKILL_DIR}` — never write handoff notes into the skill directory.** 如果用户明确要求「不要修改项目内其他文件」，跳过创建或写入。

1. **新对话先读**（并入 Phase 0）：同时检查 `当前进度` 和 `未解决`。若 `当前进度` 显示同一任务已经在阶段 2 获确认、且需求没有变化，直接复述断点位置（已完成什么、下一步做什么）并接手继续，不要重复提问。
2. **何时写入**：阶段 2 确认开工时；每完成一个里程碑切片后；上下文偏长、遇到阻塞或用户说「先停 / 下次继续」时；本轮回复结束前。
3. **何时清理**：Bug 修好立刻从 `未解决` 删除；整个任务验收完成后，把 `当前进度` 标为已完成或清掉旧待办，避免下次误续接。

标准模板见 `references/templates.md` 第 4 节。

---

## 阶段 1：侦察、读规矩与澄清（< 95%）

### Phase 0：只读侦察

问第一个问题之前，先只读检查上下文。**Resolve the absolute workspace path before touching anything** (session Workspace Folder / path named by the user); all subsequent reads/writes are rooted there, kept distinct from `${SKILL_DIR}`.

1. **断点与历史问题**：若工作区里存在 `问题清单.md` 或 `ISSUES.md`，先读一遍，判断是否直接续接。
2. **项目硬规矩（Constitution）**：优先读取已存在的规则文件（如 `AGENTS.md`、`CLAUDE.md`、`.cursorrules`、`CONTRIBUTING.md`、`README.md`），把里面的规范、禁止项和架构约定当作不可违反的前提。
3. **项目结构与资产**：查看关键配置（`package.json`、`pyproject.toml`、`requirements.txt` 等）、目录结构、已有素材与相关文档。需要结构化画像时运行：
   ```bash
   python "${SKILL_DIR}/scripts/scan_skills.py" --project "<项目路径>" --profile --json
   ```
4. **已知信息归类**：把用户消息和项目里已写明的信息映射到 6 维表，已明确部分直接计分，不再重问；初步判断任务档位（`S`/`M`/`L`）和类别。

Phase 0 保持只读，不修改业务文件。

### Phase 1–2：梳理缺口并追问

内部整理真正会改变结果的缺口（不把整段推理甩给用户），然后遵守以下规则提问：

1. 每轮最多 3 个问题（`M` 档通常 1–2 个），问完即停，不自问自答。
2. 先用一两句话复述目前理解（含项目侦察结论），方便用户直接纠正偏差。
3. 只问影响结果的问题；能自己查到的事实自己查。
4. 能枚举的问题尽量给 2–4 个选项并标注推荐项。
5. 每轮后重新更新 6 维得分，已明确项不再重问。
6. 最多 5 轮；第 5 轮仍未满 95% 时，列出当前理解、未决项与推荐默认值，等用户拍板。
7. 无法交互（无人值守）时，采用合理默认值并明确标出每条假设后继续。

---

## 阶段 2：输出方案并暂停确认（>= 95%）

按需读取 `references/templates.md`，根据档位选用对应模板：

- **`M` 档（已有项目改功能）**：输出 **Delta 变更方案**（新增 / 修改 / 删除 / 不碰）、遵守的项目规则、关键假设（标高/中影响）、可验证验收标准。
- **`L` 档（新项目 / 大需求）**：先判断是否需要**宏拆解与依赖排序**（大需求拆成有先后顺序的独立切片，防上下文溢出），再输出功能清单、模块与数据流、项目硬约束、关键假设（高/中影响）、可验证验收标准、以及**每步可独立验证的执行切片**。

发给用户前做 5 秒规格完整性检查（见 `references/templates.md` 第 3 节）：确认包含「做什么 / 不做什么 / 显式假设 / 可证伪验收条件」，不夹带「好看、流畅、稳定」这类空词。

结尾明确暂停：`确认没问题的话回复「开始」，我就去匹配技能并按第 1 步开工。`

---

## 阶段 3：匹配技能、切片执行与证据验收（确认后）

### Phase 4：先扫本机，不够再找 GitHub

1. **本机全生态扫描**（不要靠记忆挑技能）：
   ```bash
   # 加权匹配（默认返回全部达标项，并叠加成功记忆）
   python "${SKILL_DIR}/scripts/scan_skills.py" --project "<项目路径>" --match "<任务描述>" --json

   # 复合需求拆分子任务分别匹配
   python "${SKILL_DIR}/scripts/scan_skills.py" --project "<项目路径>" --decompose "<复合需求>" --json

   # 其他常用：全量清单 / 画像 / 记忆 / 体检 / 过滤
   python "${SKILL_DIR}/scripts/scan_skills.py" --json
   python "${SKILL_DIR}/scripts/scan_skills.py" --user-only --json
   python "${SKILL_DIR}/scripts/scan_skills.py" --recall "<需求>" --json
   python "${SKILL_DIR}/scripts/scan_skills.py" --record-success "<需求>" --skills "技能A,技能B"
   python "${SKILL_DIR}/scripts/scan_skills.py" --health "<技能名或路径>"
   python "${SKILL_DIR}/scripts/scan_skills.py" --kw PPT --kw 演示
   ```
   `--match` 返回分层：`core`（≥最高分 70%，优先加载）、`support`（40%–70%，按需补充）、`backup`（<40% 但过门槛，备用）。常用参数：`--min-score`（默认 10）、`--top N`（默认 0 不限）、`--no-history`。若 `results` 为空或缺少关键能力，进入下一步。

2. **GitHub 检索与安全审查部署**（无 `requests` 自动退回标准库 `urllib`）：
   ```bash
   SCRIPT="${SKILL_DIR}/scripts/github_skill.py"
   python "$SCRIPT" search "frontend design system" --limit 10
   python "$SCRIPT" inspect <owner>/<repo>
   python "$SCRIPT" install <owner>/<repo> --skill <目录名> --name <本地名> --dry-run
   python "$SCRIPT" install <owner>/<repo> --skill <目录名> --name <本地名>
   ```
   装前核对 frontmatter 与查重，必须通过安全审查（危险命令、路径穿越、文件/总体积/zip 限制）；装后运行 `scan_skills.py --health <新技能名>` 验证，并在交付时列出新装技能名称和用途。断网或限流时如实告知。

3. **简短汇报后加载**：用几行说明扫描总数、命中分层与本次加载的技能（`core` -> `support`）。优先用当前 Agent 的技能加载工具，否则直接读目标 `SKILL.md`。涉及外部插件/账号时先确认已授权。

### Phase 5：切片执行、证据验证与收尾

1. **切片推进**：按阶段 2 排好的依赖顺序逐段完成，每段完成即做最小验证，不攒到最后一次性爆雷。
2. **证据验证（硬门禁）**：对照 `references/guardrails.md` 的验证分级，逐条核对验收标准并**跑出真实结果**（测试、编译/语法检查、实际输出、或浏览器检查）。因环境/权限受限无法实测的部分，必须如实标明「未验证 + 原因 + 可复现命令」，严禁空口说已通过。
3. **如实汇报**：说明改了哪些文件、用了哪些技能、实际验证结果和剩余限制。
4. **记录与清理**：
   - 用户明确认可交付后，再执行 `--record-success` 写入 `data/success_memory.json`。
   - 若允许修改项目文件，同步更新 `问题清单.md`（或 `ISSUES.md`）：清掉已解决 Bug，更新最新进度/下一步动作；全部完成则标为已完成。

---

## 附：技能健康体检

当用户问「某技能报错了」「下载后是不是坏了」时：

1. 运行 `python "${SKILL_DIR}/scripts/scan_skills.py" --health "<技能名>"`。
2. 区分真故障与误报：
   - 完整性检查 `rc=0`、引用文件 0 缺失、`.py` 语法 0 错误即本体正常。
   - Windows 上 `python3` 可能是商店占位符（退出码 9009），脚本内部已统一走 `sys.executable`。
   - 直接跑 `python xxx/cli.py` 触发相对导入 `ImportError` 属调用方式问题，应走顶层入口。
   - 目录文件数多通常是模板资产，体检只作 `WARN`。
3. 真故障给出具体失败项和最小修复建议；提醒静态体检覆盖不到运行时 pip 依赖、API Key 和网络连通性。

---

## 资源导航（按需加载）

- `references/templates.md`：`M` 档 Delta 模板、`L` 档完整框架模板、规格自检清单、`问题清单.md` 断点续接模板
- `references/guardrails.md`：完整反偷懒借口表、各类产物的最低证据验证分级
- `scripts/skill_paths.py`：跨平台技能目录探测与 `--install-targets`
- `scripts/scan_skills.py`：扫描、项目画像、加权匹配、分解、记忆与健康体检
- `scripts/github_skill.py`：GitHub 搜索、审查与部署（支持 `--dry-run`）
- `data/success_memory.json`：成功经验库（最多 200 条）
- `<项目根目录>/问题清单.md`（或已有 `ISSUES.md`）：跨会话断点续接与问题追踪

## 速记

先锚定工作区（绝不改技能自身） -> 判档位（S/M/L） -> 读断点与项目硬规矩 -> 缺口追问到 95% -> 出框架/Delta + 关键假设等确认 -> 本机优先匹配，不够去 GitHub 审查部署 -> 切片执行 + 实测证据验收 -> 更新断点与记忆。
