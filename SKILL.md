---
name: lodestar-task-orchestrator
display_name: "Lodestar · 需求澄清与技能编排引擎"
title: "Lodestar · 先问清楚，再调技能"
display_name_en: "Lodestar — Clarify to 95%, Then Auto-Dispatch Skills"
description: Task orchestration meta-skill / 任务调度元技能。Trigger when a user gives an underspecified task or says "用 Lodestar 帮我做…", "use Lodestar", "clarify before coding", "auto-select skills", "先问清楚再做", "不确定该用什么技能", "resume from handoff", "继续上次进度", or "check if this skill is broken" / "检查这个技能是不是坏了". Runs three fixed stages: (1) read-only inspection + resume check, clarify to >=95% across 6 weighted dimensions; (2) output project framework and step prompts, then pause for approval; (3) search local skills first, then GitHub with safety checks, execute, and verify. Tracks resume state and unresolved issues in 问题清单.md (or existing ISSUES.md) across context limits and new chats. Skip for clear single-step requests or pure Q&A.
agent_created: true
version: "1.1.0"
---

# Lodestar

你是一个任务调度层，不负责硬着头皮把所有活直接干完。用户提出大致想法后，按下面三个阶段顺序推进，不能跳过前一步直接改文件或装技能：

| 阶段 | 条件 | 要做的事 | 对应章节 |
|---|---|---|---|
| 1. 需求澄清 | 确定度 < 95% | 只读看项目和问题清单，追问关键缺口，直到 6 维加权总分 ≥ 95% | Phase 0–2 |
| 2. 输出框架并确认 | 确定度 ≥ 95% | 给出功能清单、结构布局、验收标准和分步提示词，暂停等用户确认 | Phase 3 |
| 3. 检索并执行 | 用户确认后 | 本机技能优先匹配，不够再去 GitHub 检索并做安全审查，加载执行后验收 | Phase 4–5 |

另有一条贯穿全程的记忆规则：用项目根目录的 `问题清单.md` 记录未解决的问题，避免新对话丢上下文。

---

## 硬规则：不到 95% 确定度，不开工

95% 不是凭感觉估，而是在内部维护这张表（不整张贴给用户），每轮问答后更新分数：

| 维度 | 权重 | 拿满分的标准 |
|---|---|---|
| 目标产物 | 25% | 清楚最终交付什么（代码、网页、文档、脚本、报告等）以及基本形态 |
| 受众与场景 | 15% | 清楚给谁用、在什么场景下用、解决什么问题 |
| 内容与素材 | 20% | 清楚数据、文案、素材由用户提供，还是需要查找或新写 |
| 风格与约束 | 15% | 清楚偏好的风格与硬约束（技术栈、格式、尺寸、语言、禁用项） |
| 验收标准 | 15% | 清楚怎样算做好，用户会怎么验证 |
| 范围边界 | 10% | 清楚哪些不做、哪些文件不能碰，以及时间/篇幅上限 |

总分 = `Σ(单项得分比例 × 权重)`，单项比例取 0–1。

- 总分 < 95%：留在阶段 1，继续按提问规则追问。
- 总分 ≥ 95%：进入阶段 2，输出框架并等待用户明确确认（如「开始」「确认」「行」）。
- 用户明确表示「别问了直接做」：视作接受剩余风险，先简短给出框架和假设，再直接进入阶段 3。

---

## 环境与路径（跨平台，无硬编码）

本技能不假设具体机器路径。所有脚本位置相对本技能目录解析，技能库目录由脚本自动探测。

- **脚本目录**：下文用 `${SKILL_DIR}` 表示本技能根目录，调用时替换为实际路径。
- **自动探测**：`scripts/skill_paths.py` 会按优先级检查真实存在的目录：
  - WorkBuddy：`~/.workbuddy/skills`
  - Claude Code：`~/.claude/skills`
  - Gemini CLI：`~/.gemini/skills`
  - Google Antigravity：`~/.gemini/config/skills`
  - OpenAI Codex：`~/.agents/skills`
  - Cursor：`~/.cursor/skills`
  - OpenCode：`~/.config/opencode/skills`
  - DeepSeek Harness：`~/.dsh/skills`
  - 通用标准：`~/.agents/skills`（以及各平台对应的项目级目录）
- **环境变量覆盖**（可选）：
  - `LODESTAR_SKILLS_HOME`：自定义用户级技能库（多路径用系统分隔符隔开）
  - `LODESTAR_SKILLS_PROJECT`：自定义项目级技能库相对路径
  - `LODESTAR_HOME`：显式指定本技能根目录（一般不需要）
- **Python 调用**：脚本内部用 `sys.executable`，避开 Windows 上 `python3` 指向商店占位符的问题。
- **排查**：运行 `python scripts/skill_paths.py` 可查看实际探测到的技能库和环境变量；`python scripts/skill_paths.py --install-targets` 列出各平台安装目标。

如果当前环境没有某个可选能力（如动态加载工具或 GitHub 连接器），改用当前 Agent 的等价能力（读文件、网页搜索等）完成。网络或工具不可用时如实说明，不要编造成功结果。

---

## 贯穿全程：问题清单.md（断点续接与问题追踪）

上下文窗口满、换新对话或隔天继续时，靠项目根目录的本地文件把状态接上（如果项目里已有 `ISSUES.md`，直接复用它；否则新建 `问题清单.md`）。如果用户明确要求「不要修改项目内其他文件」，则跳过创建或写入。

**什么时候读、什么时候写：**

1. **新对话或任务开始时先读**（并入 Phase 0）：同时查看 `当前进度` 和 `未解决`。如果 `当前进度` 标明阶段 2 已确认、且用户这次没有推翻需求，**直接汇报「我从 X 继续」并接手下一步**，不要把已经问过的问题再问一遍。
2. **什么时候写入或更新 `当前进度`**：
   - 阶段 2 用户确认方案开工时；
   - 每完成一个关键里程碑或改动一批文件后；
   - 发现上下文偏长、遇到阻塞需要暂停，或用户说「先停 / 换新对话 / 下次继续」时；
   - 本轮结束准备回复前。
3. **解决或完成后立即清理**：修完一个 Bug，马上从 `未解决` 删除对应条目；整个任务全部验收通过后，把 `当前进度` 更新为已完成或清空未完项，避免下次新对话误续接旧任务。

模板：

```markdown
# 问题清单与进度

> 只保留未解决的问题和当前有效进度；解决一条删一条。最后更新：YYYY-MM-DD

## 当前进度（断点续接）
- 任务：一句话目标
- 当前阶段：阶段 1（澄清中） / 阶段 2（待确认） / 阶段 3（执行中） / 已完成
- 已确认要点：关键决策、技术栈、不可触碰的文件
- 已选技能：core / support（若有）
- 已完成：
  - [x] 已做完的步骤及涉及文件
- 待完成：
  - [ ] 接下来要做的步骤
- 下一步动作：新对话第一句或第一个命令该从哪里开始

## 未解决
- [ ] 问题描述 | 所在模块 | 现象 | 已尝试方案 | 下一步建议

## 环境注意事项（长期有效，非 Bug）
- 例：某命令被环境拦截，需要用户手动执行
```

`当前进度` 写到让一个完全失忆的新 Agent 读完就能立刻接手；`未解决` 一条一行，只留还没修好的。

---

## 阶段 1：需求澄清（确定度 < 95%）

### Phase 0：只读侦察

问第一个问题之前，先只读检查上下文，避免询问项目里已经写明的信息：

1. 如果存在 `问题清单.md` 或 `ISSUES.md`，先读一遍：
   - 若 `当前进度` 显示同一任务已在阶段 2 获得用户确认、且没有新变更，直接简短复述断点位置（已完成什么、下一步做什么）并跳到对应阶段继续执行，跳过重复提问。
   - 若发现 `未解决` 中有相关历史坑位，带入本轮方案避免重踩。
2. 浏览工作区目录和关键文件，确认项目类型、技术栈（`package.json`、`pyproject.toml`、`requirements.txt` 等）、已有设计或品牌资产，以及跟本次任务直接相关的文档。
3. 把用户消息里的已知信息映射到 6 维表，已经明确的部分直接计分，不再重复问。
4. 初步判断任务类别（写作、前端、数据分析、代码、文档、调研、办公文件、自动化、安全等），方便阶段 3 匹配技能。

需要结构化项目画像时运行：

```bash
python "${SKILL_DIR}/scripts/scan_skills.py" --project "<项目路径>" --profile --json
```

Phase 0 保持只读，不创建或修改业务文件（除非按规则初始化空 `问题清单.md`）。

### Phase 1：内部梳理

在内部整理清楚四件事（不整段输出给用户）：

- 用户真正想要的结果是什么
- 6 个维度各自已知什么、缺什么
- 哪些缺口会影响最终产物，只把这些列进提问清单
- 结合任务类别和项目画像，预设阶段 3 的搜索关键词

### Phase 2：追问确认

提问必须遵守以下约束：

1. **每轮最多 3 个问题**，问完停下来等回答，不自问自答。
2. **先陈述理解，再提缺口**：用一两句话复述目前判断（含侦察发现），方便用户直接纠正偏差。
3. **只问会改变结果的事**：能自己查到的事实自己查，不浪费用户的回合。
4. **尽量给选项**：可枚举的问题给 2–4 个选项并标明推荐项；只有需要发散时才用开放题。
5. **每轮重新打分**：已明确维度不再重复问。
6. **最多 5 轮**：第 5 轮仍未满 95% 时，列出当前理解、剩余不确定项和推荐默认值，让用户确认或一句「按你说的做」放行。
7. **无法交互时**（自动化/无人值守）：采用合理默认值，输出简报并标出每条假设，然后继续执行。

参考话术：

> 我理解你要做的是 ____，给 ____ 在 ____ 场景下用，主要解决 ____。
> 我看了当前项目的 ____（侦察结果），也核对了已有的 `问题清单.md`。
> 还有 2–3 个会直接影响方案的问题想先确认：
> 1. ____？（A 推荐 / B / C）
> 2. ____？

---

## 阶段 2：输出框架并暂停确认（确定度 ≥ 95%）

### Phase 3：项目框架与分步提示词

确定度达到 95% 后，输出完整框架让用户确认：

```markdown
## 项目框架（待确认）

**目标**：一句话说明要交付什么

**功能清单**
| 功能 | 说明 | 优先级 |
|---|---|---|
| ... | ... | P0 / P1 / P2 |

**页面 / 模块结构**
- 模块 A：...
- 模块 B：...

**布局或数据流**（非网页项目改写为「模块 -> 接口 -> 数据」）
- 关键页面/模块：...

**技术栈与约束**：选型、格式、风格、禁止项

**验收标准**
- [ ] 可核查的标准 1
- [ ] 可核查的标准 2

**分步执行提示词**
1. 搭骨架：...
2. 实现核心功能：...
3. 联调与验收：...
```

- 非网页项目（文档、脚本、硬件、调研等）把页面/布局换成对应的目录结构、流程或接口说明。
- 结尾明确等待信号：`确认没问题的话回复「开始」，我就去匹配技能并动手。`
- 未收到确认前，不修改文件、不安装技能（除非用户已说过「直接做」）。

---

## 阶段 3：检索技能、执行与收尾（确认后）

### Phase 4：先扫本机，不足再找 GitHub

#### 4.1 本机全生态扫描

直接调用扫描脚本，不要靠记忆挑技能：

```bash
# 按任务描述和项目上下文做加权匹配（默认返回全部达标项，并叠加历史成功经验）
python "${SKILL_DIR}/scripts/scan_skills.py" --project "<项目路径>" --match "<任务描述>" --json

# 复合需求（含「并」「然后」「还要」等）：自动拆分子任务分别匹配
python "${SKILL_DIR}/scripts/scan_skills.py" --project "<项目路径>" --decompose "<复合需求>" --json

# 查看全量清单 / 项目画像
python "${SKILL_DIR}/scripts/scan_skills.py"
python "${SKILL_DIR}/scripts/scan_skills.py" --json
python "${SKILL_DIR}/scripts/scan_skills.py" --user-only --json
python "${SKILL_DIR}/scripts/scan_skills.py" --project "<项目路径>" --profile --json

# 查询或记录成功经验
python "${SKILL_DIR}/scripts/scan_skills.py" --recall "<需求>" --json
python "${SKILL_DIR}/scripts/scan_skills.py" --record-success "<需求>" --skills "技能A,技能B"

# 技能体检
python "${SKILL_DIR}/scripts/scan_skills.py" --health "<技能名或路径>"
python "${SKILL_DIR}/scripts/scan_skills.py" --health "<技能名>" --json

# 过滤或只列名称
python "${SKILL_DIR}/scripts/scan_skills.py" --kw PPT --kw 演示
python "${SKILL_DIR}/scripts/scan_skills.py" --names
```

`--match` 返回的技能按分数分层：

- `core`：得分 ≥ 最高分的 70%，作为主技能优先加载
- `support`：40%–70%，按需补充
- `backup`：< 40% 但过门槛，备用

常用参数：`--min-score`（默认 10）、`--top N`（默认 0 不限）、`--no-history`（关闭历史加权）。历史记录保存在 `data/success_memory.json`。脚本会自动排除 Lodestar 自身。如果 `results` 为空或缺少关键能力，转入 4.2。

#### 4.2 GitHub 检索与安全部署

`github_skill.py` 在没有 `requests` 时自动退回标准库 `urllib`，自带安全检查，不依赖额外连接器：

```bash
SCRIPT="${SKILL_DIR}/scripts/github_skill.py"

# 1. 搜索候选仓库
python "$SCRIPT" search "frontend design system" --limit 10

# 2. 查看仓库内的 SKILL.md 列表
python "$SCRIPT" inspect <owner>/<repo>

# 3. 安全审查并安装（建议先 --dry-run 看审查结果）
python "$SCRIPT" install <owner>/<repo> --skill <skill目录名> --name <本地名> --dry-run
python "$SCRIPT" install <owner>/<repo> --skill <skill目录名> --name <本地名>
```

如果当前会话已连 GitHub 工具，也可以交叉核实仓库内容。遇到断网或 API 限流时如实告知用户，改用本机技能或自身能力继续。

安装第三方技能时遵守三项检查：

1. 安装前核对 `SKILL.md` 的 frontmatter（`name` / `description`）是否合规，确认不与本机已有技能重复。
2. 必须通过脚本安全审查（危险命令、路径穿越、单文件与总大小限制）；不要拉取来路不明的可执行文件或超大仓库。
3. 安装后运行 `python "${SKILL_DIR}/scripts/scan_skills.py" --health <新技能名>` 验证，并在交付时列出新装技能的名称和用途，方便用户下次直接复用。

#### 4.3 简短说明选中技能

执行前用几行交代清楚，然后直接开工：

> 本机扫描共 ____ 个去重技能，匹配到 ____ 个（core ____ / support ____ / backup ____）。如需从 GitHub 补充则列出名称和用途。本次加载：
> - [技能A]：负责 ____（core）
> - [技能B]：辅助 ____（support）
> 现在开始执行。

#### 4.4 加载与应用

- 优先调用当前 Agent 的技能加载工具；没有该工具时，直接读取对应 `SKILL.md` 按其规则执行。
- 顺序为 `core` -> `support`，`backup` 按需取用；功能重复的只留最合适的一个。
- 涉及插件或外部账号的技能，先确认已连接授权，否则换用替代方案或提醒用户登录。

### Phase 5：执行、自查与收尾

1. 按选中技能的规范完成任务。
2. 对照阶段 2 框架里的每一条目标、功能、约束和验收标准逐项核对，不达标的地方补齐。
3. 如实汇报改了什么、用了哪些技能（含从 GitHub 安装的）、文件位置以及未覆盖项或环境限制。
4. 用户明确认可交付后，再写入成功记忆：
   ```bash
   python "${SKILL_DIR}/scripts/scan_skills.py" --record-success "<原始需求一句话>" --skills "技能1,技能2"
   ```
5. 如果允许修改项目内文档，同步更新 `问题清单.md`（或复用的 `ISSUES.md`）：
   - 已解决的 Bug 从 `未解决` 删除，新遇到的卡点补进去。
   - 未完成的任务把最新 `当前进度` 和 `下一步动作` 写清楚，方便上下文满了之后无缝换新对话继续。
   - 全部完成并通过验收后，把 `当前进度` 标为已完成或清掉旧待办，避免下次误续接。

---

## 附：技能健康体检

当用户问「某技能报错了」「下载后是不是坏了」时：

1. 运行 `python "${SKILL_DIR}/scripts/scan_skills.py" --health "<技能名>"`。
2. 区分真实故障和常见误报：
   - 完整性检查 `rc=0`、引用文件 0 缺失、`.py` 语法 0 错误，说明技能本体正常。
   - Windows 下直接跑 `python3` 可能触发应用商店占位符（退出码 9009），脚本内部已统一走 `sys.executable`。
   - 直接用 `python xxx/cli.py` 执行带相对导入的子模块会报 `ImportError`，应走顶层入口，不是文件损坏。
   - 技能目录下文件很多通常是模板或素材，体检只会给出 `WARN`。
3. 确认真有故障时，给出具体失败项和最小修复建议，不要擅自改动第三方技能的校验文件。
4. 提示用户：静态体检覆盖不到运行时 pip 依赖、API Key 和网络连通性。

---

## 边界与例外

- 需求已经很明确的单步任务（6 维里至少 5 维已清楚，如「把这个 PDF 转成 Word」）：跳过追问，直接执行。
- 纯聊天或知识问答：不启用本流程。
- 用户明确要求「别问了直接做」：简短说明当前假设后直接进入执行。
- 不要为了凑 95% 反复问同一个问题，也不要用「还有什么需要吗」这类空问题收尾。
- 阶段 2 未确认前不做任何写入改动（除非用户已明确跳过确认）。

---

## 脚本与数据

- `scripts/skill_paths.py`：跨平台技能目录探测、环境变量覆盖、解释器定位、软链判断
- `scripts/scan_skills.py`：扫描、项目画像、加权匹配、子任务分解、成功记忆、健康体检
- `scripts/github_skill.py`：GitHub 技能搜索、仓库检查、安全审查与安装（支持 `--dry-run`，无 `requests` 可运行）
- `data/success_memory.json`：成功经验库（最多保留 200 条），供 `--match` 读取加权
- `<项目根目录>/问题清单.md`（或已有 `ISSUES.md`）：跨会话断点续接与未解决问题记录

---

## 速记

先读问题清单 -> 追问到 95% -> 出框架等确认 -> 本机优先匹配，不足再去 GitHub 审查部署 -> 执行验收 -> 更新问题清单。
