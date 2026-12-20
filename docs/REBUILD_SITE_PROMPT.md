# 给 Antigravity 的提示词：重做 Lodestar 官网

> 用法：把下面「提示词正文」整段复制给 Antigravity（Google Antigravity / Gemini），它会重写官网。
> 它只负责产出 HTML 文件，**不要自己部署**；写完由 WorkBuddy 这边发布替换现有链接。
> 文件位置：`D:\MyDesktop\Lodestar\docs\REBUILD_SITE_PROMPT.md`

---

## 提示词正文（从这里开始复制）

```text
你是资深产品设计师 + 前端工程师。请重做 Lodestar 开源项目的官网（单页静态站点）。

【一、背景：这是什么项目】
Lodestar（北极星）是一个给 AI 编程 Agent 用的「元技能」：用户抛出一个模糊想法，它会先把需求追问到 95% 确定度，再输出完整方案框架并暂停等确认，确认后自动扫描本机技能库 / 去 GitHub 找现成技能、安全审查后部署执行。
仓库：https://github.com/si21sio74kei-cmyk/lodestar-task-orchestrator
目标：这是一个个人开源项目，目标是获得更多 GitHub Star。官网是 GitHub About 栏 Website 链接指向的落地页，是「看到仓库 → 决定点 Star」的转化入口。

【二、现状：当前网站为什么不行】
当前版本在 D:\MyDesktop\Lodestar\docs\site\index.html（WSL 路径 /mnt/d/MyDesktop/Lodestar/docs/site/index.html）。它功能齐全但「太普通」——典型的 AI 生成模板感：
- 满屏 emoji 当图标（🧭🔍🛡️🌐🪶🧠）
- 彩虹渐变文字、radial-gradient 光晕背景
- 一堆等宽圆角卡片排成网格
- 所有区块都居中对齐，千篇一律的「标签 + 大标题 + 副标题 + 卡片」
- 视觉噪音大，没有记忆点，不像一个能被记住的产品

请先读一遍这个文件了解现有内容与事实，然后**推翻视觉重做**，不要小修小补。

【三、设计方向：极简高级（第一优先级）】
参考标杆：Linear、Raycast、Vercel、Stripe Docs 的官网质感。关键词：克制、留白、编辑感、一个强调色、细节见功力。

必须做到：
1. 单一强调色体系：深底（#0a0a0b 一类）配一个强调色（建议琥珀 #f5b942 或暖白），不要多色渐变。全站颜色控制在 4-5 个以内。
2. 排版驱动：靠字号、字重、行高、字距建立层级，而不是靠卡片边框。标题用 600/700 字重，正文 400，不要滥用 800。
3. 大量留白：section 之间 100px+，内容区最大宽度 1000-1100px，行宽控制在 65-75 字符。
4. 不对称布局：首屏用「左侧文案 + 右侧一个终端/代码块视觉主体」，不要居中大标题。至少 2 个区块用左对齐的编辑式排版。
5. 图标全部用内联 SVG 线性图标（stroke 1.5，currentColor），**禁止用 emoji 当图标**。
6. 动效克制：只在 hover 和滚动进入时，200-300ms ease，不要粒子、不要视差、不要自动轮播。可以有一个很轻的滚动渐显（IntersectionObserver）。
7. 一级分隔用 1px 细线，不要到处加卡片背景。卡片最多用于「平台矩阵」和安装区。
8. 首屏放一个真实感的终端窗口：显示 `用 Lodestar 帮我做一个校园报名系统` 的输入，以及三阶段输出片段，带一个复制按钮。这是视觉主体。

明确禁止（做了就算失败）：
- ❌ emoji 当图标（🧭🔍🛡️🌐🪶🧠 这类全部换成 SVG）
- ❌ 彩虹渐变文字、radial-gradient 光晕背景
- ❌ 「Why X / Highlights / Compatibility」这种模板式英文小标签
- ❌ 所有区块居中对齐的万能三段式
- ❌ 大圆角卡片堆成 3 列网格
- ❌ 引入 Tailwind CDN / 外部字体 / 外部图标库 / 任何外部 JS
- ❌ 编造不存在的数据、用户数、合作方

【四、获星优化（第二优先级）】
1. 导航右上角常驻一个 Star on GitHub 按钮；首屏主 CTA 就是 Star。
2. 首屏 3 秒内必须看懂：一句话价值主张 + 一行可复制的调用示例 + 三个数字（95% 确定度门槛 / 9 平台 / 0 硬编码路径）。
3. 用「Before / After」对比讲痛点（没有 Lodestar vs 有 Lodestar），但用简洁的双栏文本 + 细线，不要做成两张大卡片。
4. 安装区做 3 个 tab（自动安装 / 交给 Agent / 复制命令），命令块带一键复制按钮，复制后按钮短暂显示「已复制」。
5. 结尾 CTA 不要乞讨式要星，用：「如果它帮你省下过反复纠正 AI 的时间，点个 Star 就是最好的支持。」
6. 全站所有 GitHub 链接指向 https://github.com/si21sio74kei-cmyk/lodestar-task-orchestrator ，加 target="_blank" rel="noopener"。

【五、必须保留的事实（严禁编造）】
- 名字 Lodestar，中文副标题「需求澄清与技能编排引擎」，MIT License
- 三阶段工作流（顺序不可颠倒）：
  1. 需求澄清（把握度 <95%）：每轮最多问 3 个问题，6 个加权维度打分，维度为 目标产物25% / 受众场景15% / 内容素材20% / 风格约束15% / 验收标准15% / 范围边界10%
  2. 出框架并确认（≥95%）：输出核心功能、模块结构、界面布局、技术约束、验收标准 + 分步提示词，暂停等用户确认
  3. 检索并部署（确认后）：本地技能优先 → 不够去 GitHub 搜 → 安全审查 → 部署 → 验证 → 更新问题清单.md
- 铁律：不到 95% 确定度，绝不开始工作
- 9 个平台与用户级路径（只列真实存在的）：
  WorkBuddy ~/.workbuddy/skills ｜ Claude Code ~/.claude/skills ｜ Gemini CLI ~/.gemini/skills ｜ Antigravity ~/.gemini/config/skills ｜ OpenAI Codex ~/.agents/skills ｜ Cursor ~/.cursor/skills ｜ OpenCode ~/.config/opencode/skills ｜ DeepSeek Harness ~/.dsh/skills ｜ 通用标准 ~/.agents/skills
- 关键洞察：.agents/skills 是跨客户端通用标准，Codex / Cursor / OpenCode / DeepSeek Harness / Antigravity 都认，一份覆盖大多数平台
- 安装命令：
  git clone https://github.com/si21sio74kei-cmyk/lodestar-task-orchestrator.git
  cd lodestar-task-orchestrator
  bash install.sh          # macOS / Linux / Git Bash
  .\install.ps1            # Windows PowerShell
- 交给 Agent：让它读仓库根目录 AGENT_SETUP.md，跑 python scripts/skill_paths.py --install-targets 探测路径
- 自检：python scripts/scan_skills.py --health .
- 亮点：6 维确定度打分、本地优先发现、GitHub 装前安全审查、零硬编码路径（自动探测）、无 requests 也能跑（标准库兜底）、成功记忆自我积累

【六、技术约束】
- 输出单个文件 index.html，CSS 和 JS 全部内联，零外部依赖（字体用系统字体栈，图标用内联 SVG）
- 必须保留这行 analytics 标签在 <head> 里，原样保留：
  <script async src="https://cdn.jsdelivr.net/npm/@tencent-ai/workbuddy-analytics@latest/lib/analytics.global.js"></script>
- 响应式：375px 手机到 1440px 桌面都要正常
- 语义化 HTML（header/nav/section/footer），链接和按钮有可访问名称，正文与背景对比度 ≥ 4.5:1
- tab 切换、复制按钮的 JS 用原生实现，简洁可靠
- 中文为主，品牌名和技术术语用英文
- 不修改仓库里任何其他文件

【七、交付方式（非常重要）】
- 只覆盖写入这一个文件：D:\MyDesktop\Lodestar\docs\site\index.html（WSL 里是 /mnt/d/MyDesktop/Lodestar/docs/site/index.html）
- **不要自己部署、不要调用任何发布工具、不要把链接发给别人**。发布由 WorkBuddy 这边完成。
- 写完后直接告诉我：改了什么、文件绝对路径、有没有遗留问题。

【八、完成前自检（逐条确认）】
- [ ] 1440px 和 390px 宽度下都好看，无横向滚动
- [ ] 首屏 3 秒内能看懂价值、找到 Star 按钮、看到三个数字
- [ ] 全站没有一个 emoji 图标，图标都是内联 SVG
- [ ] 没有任何外部 JS/CSS/字体依赖（analytics 那行除外）
- [ ] 三阶段、9 平台、安装命令、事实数字全部与上面一致，没有编造
- [ ] tab 切换和复制按钮实际可用
- [ ] 保留 analytics 标签
- [ ] 只改了 index.html 这一个文件

完成后按【七】回报。
```

## 提示词正文（到这里结束）

---

## 给你的补充说明（不用复制给 Antigravity）

- **为什么强调"禁止 emoji / 渐变 / 卡片网格"**：这正是当前版"太普通"的根源。把禁区写死，比只说"做得高级"有效得多。
- **交付路径**：Antigravity 在 WSL Ubuntu 里，Windows 的 D 盘挂载为 `/mnt/d/`，所以它能写到 `/mnt/d/MyDesktop/Lodestar/docs/site/index.html`，和本地路径是同一个文件。
- **部署**：它写完告诉我后，我用发布工具重新发布同一目录，拿到新链接后更新 GitHub About 的 Website 字段。如果你希望保留现有链接不变，我也会先确认覆盖是否生效。
- 如果 Antigravity 做出来的版本你还是觉得不够好，把它的输出发我，我可以基于它继续调提示词或直接接手改。
