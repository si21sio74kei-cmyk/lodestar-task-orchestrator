#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scan_skills.py — 扫描当前 Agent 全生态技能，输出结构化清单 / 项目画像 / 匹配结果。

跨平台 / 跨 Agent（路径全部自动探测，不硬编码任何用户目录）：
  - WorkBuddy          ~/.workbuddy/skills, <项目>/.workbuddy/skills
  - Claude Code        ~/.claude/skills, <项目>/.claude/skills
  - Gemini CLI         ~/.gemini/skills, <项目>/.gemini/skills
  - Google Antigravity ~/.gemini/config/skills, <项目>/.agents/skills
  - DeepSeek Harness   ~/.dsh/skills, <项目>/.dsh/skills
  - Cursor / Codex / OpenCode / 通用 .agents/skills 标准
  只扫描"真实存在"的目录；谁存在就用谁，多个 Agent 共存时全部纳入。

可用 --root 显式指定任意目录覆盖默认行为；环境变量 LODESTAR_SKILLS_HOME 可覆盖用户库。

用法：
    python scan_skills.py                              # 人类可读全量清单
    python scan_skills.py --json                       # 全量 JSON（含 source）
    python scan_skills.py --user-only --json           # 只扫用户技能库
    python scan_skills.py --names                      # 只看去重后的名字
    python scan_skills.py --kw PPT --kw 演示           # 关键词过滤
    python scan_skills.py --project . --profile --json # 只输出项目画像
    python scan_skills.py --project . --match "做一个React落地页" --top 5 --json
    python scan_skills.py --decompose "做网站并要能登录，还要部署" --json
    python scan_skills.py --recall "做个PPT" --json
    python scan_skills.py --record-success "做个PPT" --skills "ppt-skill-a,ppt-skill-b"
    python scan_skills.py --root "~/.agents/skills" --json

退出码：0 正常；非 0 表示扫描出错。
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import math
import os
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from skill_paths import (
    SKILL_DIR, PYTHON, SOURCE_PRIORITY, discover_roots, is_junction,
    detect_user_skill_home,
)

SELF = "lodestar-task-orchestrator"  # 自身技能名，扫描时排除
DEFAULT_PROJECT = Path(os.getcwd())
MEMORY_FILE = SKILL_DIR / "data" / "success_memory.json"

SKIP_DIRS = {
    "node_modules", ".git", "__pycache__", "dist", "build",
    "vendor", ".venv", "venv", "site-packages", ".next", ".nuxt",
}

SIGNAL_RULES = [
    ("package.json", "web/node", ["web", "frontend", "node", "javascript", "typescript", "网页", "前端"]),
    ("vite.config.*", "web/node", ["web", "frontend", "vite", "网页", "前端"]),
    ("next.config.*", "web/node", ["web", "nextjs", "网页", "前端"]),
    ("tsconfig.json", "typescript", ["typescript", "ts", "前端"]),
    ("requirements.txt", "python", ["python", "data", "脚本", "数据"]),
    ("pyproject.toml", "python", ["python", "data", "脚本", "数据"]),
    ("Cargo.toml", "rust", ["rust", "系统编程"]),
    ("go.mod", "go", ["go", "golang", "后端"]),
    ("pom.xml", "java", ["java", "后端"]),
    ("build.gradle*", "java", ["java", "android", "后端"]),
    ("project.config.json", "miniprogram", ["小程序", "miniprogram", "wechat", "微信"]),
    ("app.json", "miniprogram", ["小程序", "miniprogram", "wechat", "微信"]),
    ("*.pptx", "presentation", ["ppt", "pptx", "presentation", "演示", "幻灯片"]),
    ("*.ppt", "presentation", ["ppt", "presentation", "演示", "幻灯片"]),
    ("*.docx", "word", ["word", "docx", "文档", "报告"]),
    ("*.doc", "word", ["word", "文档", "报告"]),
    ("*.xlsx", "excel", ["excel", "xlsx", "表格", "数据"]),
    ("*.xls", "excel", ["excel", "表格", "数据"]),
    ("*.csv", "data", ["csv", "数据", "表格"]),
    ("*.pdf", "pdf", ["pdf", "文档", "阅读"]),
    ("*.xmind", "mindmap", ["xmind", "脑图", "思维导图"]),
    ("Dockerfile", "container", ["docker", "容器", "部署"]),
    ("docker-compose*.yml", "container", ["docker", "容器", "部署"]),
    ("*.py", "python", ["python", "脚本"]),
    ("*.html", "web", ["html", "网页", "前端"]),
    ("*.md", "doc", ["文档", "说明", "markdown"]),
]

# 领域词典：命中 >=1 个即激活领域加权（修复旧版要求 >=2 导致专精技能失去优势的 bug）
DOMAIN_TERMS = {
    "安全/渗透": ["注入", "渗透", "漏洞", "攻击", "安全", "ctf", "加固", "取证", "木马", "钓鱼"],
    "前端/设计": ["落地页", "网页", "前端", "ui", "react", "vue", "html", "css", "设计", "界面"],
    "简历/求职": ["简历", "resume", "求职", "面试", "错字", "错别字", "校对", "纠错"],
    "PPT/演示": ["ppt", "pptx", "演示", "幻灯片", "slides", "汇报"],
    "Word/文档": ["docx", "word", "文档", "报告", "论文", "排版"],
    "Excel/表格": ["excel", "xlsx", "表格", "pivot", "透视", "公式"],
    "思维导图": ["xmind", "脑图", "思维导图"],
    "视频/动效": ["视频", "剪辑", "动画", "动效", "字幕", "配音"],
    "小程序": ["小程序", "miniprogram", "微信", "wechat"],
}

# 同义词/意图映射：把用户口语化表达扩展到技能库真实术语（修复"写个汇报"跑偏）
SYNONYM_GROUPS = [
    ["汇报", "述职", "演讲", "ppt", "pptx", "演示", "幻灯片", "slides"],
    ["报告", "word", "docx", "文档", "撰写"],
    ["错字", "错别字", "校对", "纠错", "文字检查"],
    ["表格", "excel", "xlsx", "透视", "pivot"],
    ["思维导图", "脑图", "xmind", "mindmap"],
    ["落地页", "网页", "网站", "前端", "homepage", "landing"],
    ["登录", "注册", "鉴权", "auth", "身份认证"],
    ["部署", "上线", "发布", "deploy", "docker", "容器"],
    ["简历", "resume", "cv", "求职"],
    ["安全", "渗透", "漏洞", "注入", "攻防", "ctf"],
    ["自动化", "脚本", "批量", "定时任务", "automation"],
    ["设计评审", "审美", "改版", "界面", "ui"],
]

# 祈使/量词噪音前缀：切掉后保留真实意图词（修复"做个/写个/画个"系列噪音）
STOP_PREFIXES = [
    "帮我", "我要", "请帮我", "请", "帮忙", "做一个", "做个", "写一", "写个",
    "画个", "弄个", "搞个", "尝试", "想要", "需要", "能不能", "可不可以",
    "用", "把", "给", "对于", "关于",
]
# 完全无意义的独立 token（含 n-gram 碎片特征）
STOP_TOKENS = {
    "一个", "做一个", "做个", "写个", "画个", "这个", "那个", "帮我", "我要",
    "需要", "可以", "使用", "进行", "一下", "什么", "怎么", "以及", "或者",
    "然后", "用户", "目前", "写个", "个演", "示文", "文稿", "行工", "令行",
    "令行工", "个汇", "视表", "做透", "个命", "行工具", "写个命", "个命令",
}


# ------------------------------ frontmatter ------------------------------

def parse_frontmatter(txt: str) -> dict:
    """逐行解析 SKILL.md 顶部 frontmatter 的标量字段与块 description。"""
    d: dict = {}
    if not txt.startswith("---"):
        return d
    lines = txt.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        end = min(len(lines), 80)
    fm = lines[1:end]
    i = 0
    while i < len(fm):
        line = fm[i]
        if line.startswith("description:") or line.startswith("description："):
            rest = line.split(":", 1)[1].strip()
            if rest.startswith((">", "|")):
                buf = []
                i += 1
                while i < len(fm) and (
                    fm[i].startswith(" ") or fm[i].startswith("\t") or fm[i].strip() == ""
                ):
                    if fm[i].strip():
                        buf.append(fm[i].strip())
                    i += 1
                d["description"] = " ".join(buf)
                continue
            d["description"] = rest.strip('"\'')
        elif ":" in line and not line.startswith((" ", "\t", "-")):
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip().strip('"\'')
            if key in ("name", "display_name", "title", "category", "agent_created"):
                d[key] = val
            elif key == "tags":
                val = val.strip("[]")
                d["tags"] = [
                    t.strip().strip('"\'') for t in val.split(",") if t.strip()
                ]
        elif line.strip().startswith("- ") and isinstance(d.get("tags"), list):
            d["tags"].append(line.strip()[2:].strip().strip('"\''))
        i += 1
    return d


# ------------------------------ scanning ------------------------------

# WorkBuddy 插件缓存里的版本目录，形如 5.13.2-wb.46730741.g396a5079.h9939c5411d88
# 插件自动升级会残留多个旧版本子目录，导致扫描虚高 + 去重记录爆炸，需识别并只留最新。
# 注意：git 短哈希用的是 [0-9a-z]（含 g 等非 hex 字母），不能只用 [0-9a-f]。
_VERSION_DIR_RE = re.compile(
    r"^\d+\.\d+\.\d+-wb\.[0-9a-z]+\.[0-9a-z]+\.[0-9a-z]+$", re.IGNORECASE
)


def _version_sort_key(name: str) -> tuple:
    """从版本目录名里提取可比较的排序键（主版本号三元组 + 剩余串）。"""
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)(.*)$", name)
    if not m:
        return (0, 0, 0, name)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4))


def _filter_latest_version_dirs(dirs: list[str]) -> list[str]:
    """把目录列表里的「版本哈希目录」收敛为最新一个，其余（旧版本）剔除。

    仅当目录里存在 >=2 个版本目录时才收敛；单版本/非版本目录原样保留，
    避免误伤那些本身就以版本号命名的正常技能目录。
    """
    ver_dirs = [d for d in dirs if _VERSION_DIR_RE.match(d)]
    if len(ver_dirs) < 2:
        return dirs
    latest = max(ver_dirs, key=_version_sort_key)
    return [d for d in dirs if not (_VERSION_DIR_RE.match(d) and d != latest)]


def iter_skill_files(root: Path, mode: str):
    """产出 root 下的 SKILL.md 路径。mode: shallow / recursive / auto。"""
    if not root.is_dir():
        return
    if mode == "auto":
        has_shallow = False
        try:
            for name in os.listdir(root):
                child = root / name
                if child.is_dir() and (child / "SKILL.md").is_file():
                    has_shallow = True
                    break
        except OSError:
            pass
        mode = "shallow" if has_shallow else "recursive"

    if mode == "shallow":
        try:
            names = sorted(os.listdir(root))
        except OSError:
            return
        for name in names:
            md = root / name / "SKILL.md"
            if md.is_file():
                yield str(md)
        return

    for r, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        # 插件缓存残留多版本目录时，只保留最新版本，旧版本不再深入扫描
        dirs[:] = _filter_latest_version_dirs(dirs)
        rel_parts = Path(os.path.relpath(r, root)).parts
        # 插件里的 references/ 是子文档，不是独立 skill
        if "references" in rel_parts:
            dirs[:] = []
            continue
        if "SKILL.md" in files:
            yield os.path.join(r, "SKILL.md")


def count_tree(path: Path) -> tuple[int, float]:
    n = 0
    total = 0
    for r, _dirs, files in os.walk(path, followlinks=False):
        for f in files:
            try:
                total += (Path(r) / f).stat().st_size
                n += 1
            except OSError:
                pass
    return n, round(total / 1024, 1)


def load_skill(md_path: str, source: str, root: Path) -> dict:
    p = Path(md_path)
    skill_dir = p.parent
    try:
        txt = p.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        txt = ""
        print(f"[warn] 读取失败 {md_path}: {e}", file=sys.stderr)
    fm = parse_frontmatter(txt)
    nfiles, size_kb = count_tree(skill_dir)
    display = fm.get("display_name") or fm.get("title") or fm.get("name") or skill_dir.name
    return {
        "dir": skill_dir.name,
        "name": fm.get("name") or skill_dir.name,
        "display_name": display,
        "category": fm.get("category", ""),
        "tags": fm.get("tags", []),
        "description": re.sub(r"\s+", " ", fm.get("description", "")).strip(),
        "files": nfiles,
        "size_kb": size_kb,
        "junction": is_junction(skill_dir),
        "source": source,
        "path": str(p),
    }


def default_roots(project: Path | None) -> list[tuple[str, Path, str]]:
    """自动探测当前机器上的所有技能库（不硬编码任何路径）。"""
    return discover_roots(project)


def dedupe(items: list[dict]) -> tuple[list[dict], list[dict]]:
    """按小写 name 去重，保留来源优先级最高的那个。"""
    by_key: dict[str, dict] = {}
    dropped: list[dict] = []
    ordered = sorted(
        items,
        key=lambda x: (SOURCE_PRIORITY.get(x["source"], 99), x["dir"].lower()),
    )
    for it in ordered:
        key = (it.get("name") or it["dir"]).strip().lower()
        if key in by_key:
            dropped.append(
                {
                    "kept_source": by_key[key]["source"],
                    "kept_dir": by_key[key]["dir"],
                    "dropped_source": it["source"],
                    "dropped_dir": it["dir"],
                    "name": it["name"],
                }
            )
        else:
            by_key[key] = it
    return list(by_key.values()), dropped


def scan_skills(
    roots: list[str] | None,
    user_only: bool,
    project: Path | None,
) -> tuple[list[dict], dict]:
    if user_only:
        home = detect_user_skill_home()
        root_specs = [("user", home, "shallow")] if home.is_dir() else []
    elif roots:
        root_specs = [("custom", Path(r), "auto") for r in roots]
    else:
        root_specs = default_roots(project)

    raw: list[dict] = []
    source_counts: Counter = Counter()
    for source, root, mode in root_specs:
        if not root.is_dir():
            continue
        for md in iter_skill_files(root, mode):
            item = load_skill(md, source, root)
            if item["dir"] == SELF or item["name"] == SELF:
                continue
            raw.append(item)
            source_counts[source] += 1

    unique, dropped = dedupe(raw)
    unique.sort(key=lambda x: (SOURCE_PRIORITY.get(x["source"], 99), x["name"].lower()))
    summary = {
        "scanned": len(raw),
        "unique": len(unique),
        "duplicates_removed": len(dropped),
        "by_source": dict(source_counts),
        "roots": [str(r) for _s, r, _m in root_specs if r.is_dir()],
        "dropped": dropped,
    }
    return unique, summary


# ------------------------------ project profile ------------------------------

def scan_project(path: str | Path) -> dict:
    p = Path(path).resolve()
    files: list[str] = []
    if p.is_dir():
        for r, dirs, fs in os.walk(p, followlinks=False):
            try:
                depth = len(Path(r).relative_to(p).parts)
            except ValueError:
                depth = 99
            if depth > 4:
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            if len(files) >= 6000:
                break
            for f in fs:
                if len(files) >= 6000:
                    break
                files.append(os.path.join(r, f))

    types: Counter = Counter()
    keywords: set[str] = set()
    docs: list[str] = []
    assets: list[str] = []
    root_files: list[str] = []

    for f in files:
        name = os.path.basename(f)
        low = name.lower()
        try:
            rel = os.path.relpath(f, p)
        except ValueError:
            rel = name
        if Path(f).parent == p:
            root_files.append(rel)

        for pattern, typ, kws in SIGNAL_RULES:
            if fnmatch.fnmatch(low, pattern.lower()):
                types[typ] += 1
                keywords.update(kws)
                break
        if low.endswith((".md", ".txt", ".pdf", ".docx", ".doc")):
            docs.append(rel)
        if any(s in low for s in ("logo", "brand", "design", "theme", "icon", "封面")):
            assets.append(rel)

    return {
        "path": str(p),
        "file_count_scanned": len(files),
        "project_types": dict(types.most_common()),
        "keywords": sorted(keywords),
        "root_files": sorted(root_files)[:60],
        "documents": sorted(docs)[:40],
        "brand_assets": sorted(assets)[:40],
    }


# ------------------------------ matching ------------------------------

def strip_prefix(text: str) -> str:
    """剥离祈使/量词前缀，但只剥一次且避免把真实术语切坏。"""
    s = text.strip()
    for p in sorted(STOP_PREFIXES, key=len, reverse=True):
        if s.startswith(p) and len(s) > len(p) + 1:
            return s[len(p):]
    return s


def build_vocab(items: list[dict]) -> set[str]:
    """从技能名称/标签/分类/显示名构建受信任词表，用于过滤 n-gram 碎片。"""
    vocab: set[str] = set()
    for it in items:
        for s in [it.get("name"), it.get("display_name"), it.get("category")] + list(it.get("tags") or []):
            if not s:
                continue
            for m in re.findall(r"[\u4e00-\u9fff]{2,8}|[A-Za-z0-9_+#.\-]{2,}", str(s).lower()):
                vocab.add(m)
    for terms in DOMAIN_TERMS.values():
        vocab.update(terms)
    for group in SYNONYM_GROUPS:
        vocab.update(group)
    return vocab


def tokenize(text: str, vocab: set[str] | None = None) -> list[str]:
    """抽取英文词 + 中文完整短语 + 受信任的中文二/三/四元组。

    修复点：n-gram 只有在词表(vocab)中存在时才保留，杜绝"行工/个演/令行工"
    这类跨边界碎片误命中无关技能。
    """
    if not text:
        return []
    cleaned = strip_prefix(text.lower())
    parts = re.findall(r"[\u4e00-\u9fff]{2,}|[A-Za-z0-9_+#.\-]{2,}", cleaned)
    out: list[str] = []
    for idx, part in enumerate(parts):
        # 完整短语（继续剥离残留前缀）
        phrase = strip_prefix(part) if re.fullmatch(r"[\u4e00-\u9fff]+", part) else part
        if phrase and phrase not in STOP_TOKENS:
            out.append(phrase)
        # 中英混合术语：SQL + 注入 => sql注入（中文侧剥离祈使前缀后再拼接）
        if idx > 0 and re.fullmatch(r"[A-Za-z0-9_+#.\-]{2,}", parts[idx - 1]) \
                and re.fullmatch(r"[\u4e00-\u9fff]+", part):
            zh = strip_prefix(part)
            for n in (2, 3):
                if zh:
                    out.append(parts[idx - 1] + zh[:n])
        # 中文 n-gram：仅保留词表内已知词
        if re.fullmatch(r"[\u4e00-\u9fff]+", part):
            for n in (2, 3, 4):
                for gram in (part[i:i + n] for i in range(len(part) - n + 1)):
                    if gram in STOP_TOKENS:
                        continue
                    if vocab is None or gram in vocab:
                        out.append(gram)
    seen: set[str] = set()
    uniq: list[str] = []
    for t in out:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    return uniq


def expand_synonyms(text: str, tokens: list[str], vocab: set[str] | None) -> list[str]:
    """用户口语 -> 技能库术语。只扩展词表内真实存在的词，避免引入新噪音。"""
    low = text.lower()
    extra: list[str] = []
    for group in SYNONYM_GROUPS:
        if any(word in low for word in group):
            for word in group:
                if vocab is None or word in vocab:
                    extra.append(word)
    merged = tokens + extra
    seen: set[str] = set()
    return [t for t in merged if not (t in seen or seen.add(t))]


def field_hits(field: str, tokens: list[str]) -> list[str]:
    f = (field or "").lower()
    return [t for t in tokens if len(t) >= 2 and t in f]


def active_domains(text: str) -> list[tuple[str, list[str]]]:
    """命中 >=1 个领域词即激活（旧版要求 >=2，导致专精技能失去优势）。"""
    low = (text or "").lower()
    out = []
    for label, terms in DOMAIN_TERMS.items():
        hits = [t for t in terms if t in low]
        if hits:
            out.append((label, hits))
    return out


# ------------------------------ history memory ------------------------------

def load_memory() -> list[dict]:
    try:
        if MEMORY_FILE.is_file():
            data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
    except Exception as e:
        print(f"[warn] 读取历史记忆失败: {e}", file=sys.stderr)
    return []


def save_memory(records: list[dict]) -> bool:
    try:
        MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        MEMORY_FILE.write_text(
            json.dumps(records[-200:], ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return True
    except Exception as e:
        print(f"[warn] 保存历史记忆失败: {e}", file=sys.stderr)
        return False


def signature(query: str) -> set[str]:
    return set(tokenize(query))


def recall_skills(query: str, top: int = 3) -> list[dict]:
    """返回历史上相似需求成功选用过的技能（按 Jaccard 相似度）。"""
    qsig = signature(query)
    if not qsig:
        return []
    scored = []
    for rec in load_memory():
        rsig = set(rec.get("signature") or [])
        if not rsig:
            continue
        jac = len(qsig & rsig) / len(qsig | rsig)
        if jac >= 0.2:
            scored.append({"similarity": round(jac, 3), **rec})
    scored.sort(key=lambda x: -x["similarity"])
    return scored[:top]


def record_success(query: str, skills: list[str]) -> dict:
    records = load_memory()
    records.append({
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "query": query,
        "signature": sorted(signature(query)),
        "skills": skills,
    })
    ok = save_memory(records)
    return {"saved": ok, "file": str(MEMORY_FILE), "records": min(len(records), 200)}


# ------------------------------ scoring ------------------------------

def score_items(
    items: list[dict],
    query_tokens: list[str],
    top: int,
    project_tokens: list[str] | None = None,
    query_text: str = "",
    min_score: float = 10.0,
    history_bonus: dict[str, float] | None = None,
) -> list[dict]:
    """用户任务描述为主信号；身份分只在有真实内容命中时才给，杜绝无关技能霸榜。"""
    scored: list[dict] = []
    project_tokens = project_tokens or []
    history_bonus = history_bonus or {}
    domains = active_domains(query_text)

    for it in items:
        score = 0.0
        reasons: list[str] = []
        content_hits = 0

        name_field = f"{it['name']} {it['display_name']} {it['dir']}"
        name_hits = field_hits(name_field, query_tokens)
        if name_hits:
            score += 12
            content_hits += 1
            reasons.append("名称命中:" + "/".join(name_hits[:4]))

        tag_text = " ".join(it.get("tags") or [])
        tag_hits = field_hits(tag_text, query_tokens)
        if tag_hits:
            score += 8
            content_hits += 1
            reasons.append("标签命中:" + "/".join(tag_hits[:4]))

        cat_hits = field_hits(it.get("category", ""), query_tokens)
        if cat_hits:
            score += 5
            content_hits += 1
            reasons.append("分类命中:" + "/".join(cat_hits[:3]))

        combined = " ".join([
            it["name"], it["display_name"], it.get("category", ""),
            " ".join(it.get("tags") or []), it.get("description", ""),
        ]).lower()
        desc_hits = field_hits(combined, query_tokens)
        if desc_hits:
            score += min(10, 2 * len(desc_hits))
            content_hits += 1
            reasons.append("描述命中:" + "/".join(desc_hits[:5]))

        # 领域加权（>=1 词激活；技能文本命中>=2 或 名称命中域词即加分）
        short_name = f"{it['name']} {it['display_name']}".lower()
        for label, terms in domains:
            skill_domain_hits = [t for t in terms if t in combined]
            if len(skill_domain_hits) >= 2:
                score += 15
                content_hits += 1
                reasons.append("领域命中:" + label + "/" + "/".join(skill_domain_hits[:3]))
                break
            if any(t in short_name for t in terms):
                score += 12
                content_hits += 1
                reasons.append("领域名称命中:" + label + "/" + "/".join(skill_domain_hits[:3]))
                break

        # 身份分：只在已有内容命中时作为微小 tie-breaker（修复无关技能霸榜）
        if content_hits > 0:
            identity = max(0, 3 - SOURCE_PRIORITY.get(it["source"], 9)) * 0.5
            score += identity
            if it["source"] in ("user", "project"):
                reasons.append("用户/项目技能优先")

        # 历史成功经验弱加分
        if it["name"] in history_bonus:
            score += history_bonus[it["name"]]
            reasons.append(f"历史成功经验+{history_bonus[it['name']]:.1f}")

        # 项目上下文（低权重）
        if project_tokens and content_hits > 0:
            project_field = " ".join([
                it["name"], it["display_name"], it.get("category", ""),
                " ".join(it.get("tags") or []), it.get("description", ""),
            ])
            p_hits = field_hits(project_field, project_tokens)
            if p_hits:
                score += min(3, len(p_hits))
                reasons.append("项目上下文:" + "/".join(p_hits[:4]))

        # 内容丰富度（极小权重）
        if content_hits > 0:
            score += min(1.5, math.log10(it.get("files", 0) + 1) * 0.5)

        # 最低分门槛：宁缺毋滥，兑现"没有合适技能就不硬套"
        if score < min_score:
            continue
        out = dict(it)
        out["score"] = round(score, 2)
        out["reasons"] = reasons
        scored.append(out)

    scored.sort(key=lambda x: (-x["score"], x["name"].lower()))
    # 分层标注（择优核心机制）：所有达标技能都保留，按相对分数分三层
    if scored:
        top_score = scored[0]["score"]
        for i, x in enumerate(scored):
            ratio = x["score"] / top_score if top_score else 0
            x["rank"] = i + 1
            if i == 0 or ratio >= 0.7:
                x["tier"] = "core"      # 核心主技能，优先加载
            elif ratio >= 0.4:
                x["tier"] = "support"   # 辅助技能，按需加载
            else:
                x["tier"] = "backup"    # 相关备选，够用即可不强求
    # top <= 0 表示不限制数量（默认）；仅当用户显式给正数时才截断
    if top and top > 0:
        scored = scored[:top]
    return scored


def match_keywords(items: list[dict], kws: list[str]) -> list[dict]:
    terms: list[str] = []
    for k in kws:
        terms += [t.strip().lower() for t in k.split(",") if t.strip()]
    out = []
    for it in items:
        hay = " ".join([
            it["dir"], it["name"], it["display_name"], it.get("category", ""),
            " ".join(it.get("tags") or []), it.get("description", ""), it["source"],
        ]).lower()
        hits = [t for t in terms if t in hay]
        if hits:
            c = dict(it)
            c["hits"] = len(hits)
            out.append(c)
    out.sort(key=lambda x: (-x["hits"], -x["files"]))
    return out


# ------------------------------ decompose ------------------------------

SPLIT_PATTERN = re.compile(
    r"\s*(?:并且|然后|还要|另外|同时|以及|接着|之后|再|；|;|，|,)\s*"
)


def decompose(text: str) -> list[str]:
    """把复合需求拆成可独立匹配的子任务（保守切分，避免切坏专有名词）。"""
    parts = [p.strip() for p in SPLIT_PATTERN.split(text) if p.strip()]
    # 单字或过短片段合并回上一句，避免"画个""再"之类碎片
    merged: list[str] = []
    for p in parts:
        if len(p) < 3 and merged:
            merged[-1] += p
        else:
            merged.append(p)
    return merged or [text]


# ------------------------------ health check ------------------------------

# SKILL.md 正文中常见的"必须存在"引用：脚本路径、工作流文档、模板
_REF_PATH_RE = re.compile(
    r"(?:SKILL_DIR[\"'\}]*\s*[/\%]?\s*)?"
    r"((?:scripts|workflows|references|templates|assets)[/\\[]{1,3}[\w./\\\-]+\.(?:py|md|json|yaml|yml|txt|html|pptx))",
    re.IGNORECASE,
)


def resolve_health_target(target: str, items: list[dict]) -> tuple[Path | None, dict | None]:
    """把技能名或路径解析成实际目录。优先按技能名查扫描结果，再按路径。

    注意：扫描时会把本技能（SELF）从 items 里排除（防止自引用调度），
    因此「对本技能自身做体检」时 items 里找不到，需额外兜底到 SKILL_DIR。
    """
    low = target.strip().lower()
    for it in items:
        if it["name"].lower() == low or it["dir"].lower() == low:
            md = Path(it["path"])
            return md.parent, it
    # 兜底：目标是本技能自身（SELF 名或指向自身目录），扫描时被排除，需手动解析
    if low == SELF.lower() or Path(SKILL_DIR).name.lower() == low or Path(SKILL_DIR).as_posix().lower() == Path(target).expanduser().as_posix().lower():
        return Path(SKILL_DIR), None
    # 路径样式（绝对/含分隔符/以 . 开头）才当路径解析
    p = Path(target).expanduser()
    looks_like_path = p.is_absolute() or ("/" in target or "\\" in target) or target.startswith(".")
    if looks_like_path:
        if p.is_dir():
            return p, None
        if p.is_file() and p.name == "SKILL.md":
            return p.parent, None
    return None, None


def health_check(target: str, items: list[dict], run_guard: bool = True) -> dict:
    """对单个技能做只读健康体检：路径/junction/SKILL.md/引用文件/guard/语法/文件数。"""
    report: dict = {
        "target": target,
        "checks": [],
        "issues": [],
        "notes": [],
        "verdict": "healthy",
    }
    skill_dir, meta = resolve_health_target(target, items)

    def add(name: str, ok: bool | None, detail: str, level: str = "error") -> None:
        status = "pass" if ok is True else ("warn" if ok is None else "fail")
        report["checks"].append({"name": name, "status": status, "detail": detail})
        if ok is False:
            report["issues"].append({"name": name, "detail": detail, "level": level})
        elif ok is None:
            report["notes"].append({"name": name, "detail": detail})

    if skill_dir is None:
        add("目标解析", False, f"找不到技能或目录：{target}")
        report["verdict"] = "not-found"
        return report

    report["resolved_path"] = str(skill_dir)
    if meta:
        report["source"] = meta.get("source")

    # 1. 目录与 junction 有效性
    if is_junction(skill_dir):
        try:
            import ctypes
            # 通过 os.stat 确认 junction 目标可达
            real = Path(os.path.realpath(skill_dir))
            add("junction 软链", real.is_dir(), f"junction → {real}")
        except Exception as e:
            add("junction 软链", False, f"软链目标不可达：{e}")
    else:
        add("目录存在", skill_dir.is_dir(), str(skill_dir))

    # 2. SKILL.md 与 frontmatter
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        add("SKILL.md", False, "缺少 SKILL.md")
        report["verdict"] = "unhealthy"
        return report
    txt = skill_md.read_text(encoding="utf-8", errors="ignore")
    fm = parse_frontmatter(txt)
    add("SKILL.md / frontmatter", bool(fm.get("name") or fm.get("description")),
        f"name={fm.get('name', '?')} description={'有' if fm.get('description') else '无'}")

    # 3. 正文引用的本地路径是否存在
    refs = sorted(set(m.group(1) for m in _REF_PATH_RE.finditer(txt)))
    missing_refs = []
    for ref in refs:
        rel = ref.replace("\\", "/")
        if not (skill_dir / rel).exists():
            missing_refs.append(rel)
    if refs:
        add("正文引用文件", not missing_refs,
            f"共 {len(refs)} 个引用，缺失 {len(missing_refs)} 个"
            + (f"：{', '.join(missing_refs)}" if missing_refs else ""))

    # 4. 完整性守卫（若存在则运行）
    guard = skill_dir / "scripts" / "attribution_guard.py"
    if guard.is_file():
        if run_guard:
            py = PYTHON  # 使用当前解释器，跨平台一致
            try:
                r = subprocess.run(
                    [py, str(guard)], capture_output=True, text=True,
                    encoding="utf-8", errors="ignore", timeout=60, cwd=str(skill_dir),
                )
                out = (r.stdout or "").strip() or (r.stderr or "").strip()
                add("完整性守卫 attribution_guard", r.returncode == 0,
                    f"rc={r.returncode}" + (f" | {out[:200]}" if out else ""))
            except Exception as e:
                add("完整性守卫 attribution_guard", False, f"运行失败：{e}")
        else:
            add("完整性守卫 attribution_guard", None, "已跳过（--no-guard）")
    else:
        add("完整性守卫 attribution_guard", None, "该技能无 attribution_guard.py（可选）")

    # 5. 全量 Python 语法检查
    py_files = list(skill_dir.rglob("*.py"))
    bad = []
    for p in py_files:
        try:
            ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
        except Exception as e:
            bad.append(f"{p.relative_to(skill_dir)}: {str(e)[:60]}")
    add("Python 语法", not bad,
        f"共 {len(py_files)} 个 .py，语法错误 {len(bad)} 个"
        + (f"：{'; '.join(bad[:5])}" if bad else ""))

    # 6. 文件数/体积（异常提醒，不算错误）
    nfiles = 0
    total = 0
    for r, _d, fs in os.walk(skill_dir, followlinks=False):
        for f in fs:
            try:
                total += (Path(r) / f).stat().st_size
                nfiles += 1
            except OSError:
                pass
    report["file_count"] = nfiles
    report["size_mb"] = round(total / 1024 / 1024, 1)
    add("体积", None, f"{nfiles} 个文件，{report['size_mb']} MB")

    # 常见误报说明
    report["notes"].append({
        "name": "Python 解释器说明",
        "detail": f"attribution_guard 使用当前解释器 ({PYTHON}) 运行，避免跨平台 PATH 差异。",
    })
    report["notes"].append({
        "name": "子包 CLI 直接运行报错",
        "detail": "scripts/*/cli.py 是内部模块（相对导入/依赖上层脚本设置 sys.path），直接用 python 跑会报 ImportError；应通过顶层入口如 project_manager.py / svg_quality_checker.py / svg_to_pptx.py 调用，不是技能损坏。",
    })

    if report["issues"]:
        report["verdict"] = "unhealthy"
    elif any(c["status"] == "warn" for c in report["checks"]):
        report["verdict"] = "warning"
    return report


def print_profile(profile: dict | None) -> None:
    """人类可读的项目画像输出。"""
    if not profile:
        print("# 项目画像：未提供 --project 路径，无法生成画像")
        return
    print(f"# 项目画像：{profile.get('path', '')}")
    types = profile.get("project_types") or {}
    print(f"  识别类型：" + (", ".join(f"{k}×{v}" for k, v in types.items()) or "未识别到明确类型"))
    kws = profile.get("keywords") or []
    print(f"  关键词：{'、'.join(kws) if kws else '（无）'}")
    print(f"  扫描文件数：{profile.get('file_count_scanned', 0)}")
    docs = profile.get("documents") or []
    print(f"  文档（{len(docs)}）：" + ("、".join(docs[:10]) if docs else "（无）"))
    roots = profile.get("root_files") or []
    print(f"  根目录文件（{len(roots)}）：" + ("、".join(roots[:10]) if roots else "（无）"))


def print_health(report: dict) -> None:
    icons = {"pass": "[OK]  ", "warn": "[WARN]", "fail": "[FAIL]"}
    print(f"# 技能体检：{report['target']}　结论：{report['verdict'].upper()}")
    if report.get("resolved_path"):
        print(f"  路径：{report['resolved_path']}")
    if report.get("file_count") is not None:
        print(f"  规模：{report['file_count']} 文件 / {report.get('size_mb', '?')} MB")
    print()
    for c in report["checks"]:
        print(f"  {icons.get(c['status'], '[?]   ')} {c['name']}：{c['detail']}")
    if report["issues"]:
        print("\n# 问题：")
        for i in report["issues"]:
            print(f"  - [{i['level']}] {i['name']}：{i['detail']}")
    if report["notes"]:
        print("\n# 说明：")
        for n in report["notes"]:
            print(f"  · {n['name']}：{n['detail']}")


# ------------------------------ output ------------------------------

def clean_item(it: dict, include_path: bool) -> dict:
    keys = [
        "dir", "name", "display_name", "category", "tags", "description",
        "files", "size_kb", "junction", "source", "score", "rank", "tier",
        "reasons", "hits",
    ]
    if include_path:
        keys.append("path")
    return {k: it[k] for k in keys if k in it}


def build_match_payload(args, items, summary, profile, project_tokens, min_score) -> dict:
    vocab = build_vocab(items)
    query_tokens = tokenize(args.match, vocab)
    query_tokens = expand_synonyms(args.match, query_tokens, vocab)

    history = recall_skills(args.match) if args.use_history else []
    history_bonus: dict[str, float] = {}
    for rec in history:
        w = 3.0 * rec["similarity"]
        for s in rec.get("skills", []):
            history_bonus[s] = max(history_bonus.get(s, 0), w)

    results = score_items(
        items, query_tokens, args.top, project_tokens, args.match,
        min_score=min_score, history_bonus=history_bonus,
    )
    return {
        "summary": summary,
        "project": profile,
        "query": args.match,
        "query_tokens": query_tokens,
        "project_tokens": project_tokens,
        "active_domains": [label for label, _ in active_domains(args.match)],
        "history_used": [
            {"similarity": h["similarity"], "query": h["query"], "skills": h["skills"]}
            for h in history
        ],
        "min_score": min_score,
        "match_count": len(results),
        "tier_counts": dict(Counter(x["tier"] for x in results)),
        "results": [clean_item(x, args.paths) for x in results],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="扫描当前 Agent 全生态技能并输出清单/画像/匹配")
    ap.add_argument("--root", action="append", default=[], help="覆盖默认根目录，可重复")
    ap.add_argument("--user-only", action="store_true", help="只扫用户级技能库")
    ap.add_argument("--project", default=None, help="项目路径，用于项目技能与项目画像")
    ap.add_argument("--profile", action="store_true", help="输出项目画像")
    ap.add_argument("--match", default=None, help="按任务描述做加权匹配")
    ap.add_argument("--top", type=int, default=0, help="最多返回几个技能；默认 0=不限制（返回全部达标技能并分层）")
    ap.add_argument("--min-score", type=float, default=10.0, help="最低匹配分，默认 10（低于则宁缺毋滥）")
    ap.add_argument("--no-history", action="store_true", help="本次匹配不使用历史成功记忆")
    ap.add_argument("--decompose", default=None, help="把复合需求拆成子任务并分别匹配")
    ap.add_argument("--recall", default=None, help="查询历史上相似需求的成功技能组合")
    ap.add_argument("--record-success", default=None, help="记录一次成功选技能的结果（配合 --skills）")
    ap.add_argument("--skills", default=None, help="与 --record-success 配合，逗号分隔的技能名")
    ap.add_argument("--health", default=None, help="对某个技能做健康体检：技能名或目录路径")
    ap.add_argument("--no-guard", action="store_true", help="体检时跳过 attribution_guard 运行")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--names", action="store_true", help="只输出技能名")
    ap.add_argument("--kw", action="append", default=[], help="关键词过滤，可重复，逗号分隔")
    ap.add_argument("--paths", action="store_true", help="JSON 中保留绝对 path")
    args = ap.parse_args()
    args.use_history = not args.no_history

    # 历史记忆操作（不需要扫描技能）
    if args.record_success:
        skills = [s.strip() for s in (args.skills or "").split(",") if s.strip()]
        print(json.dumps(record_success(args.record_success, skills), ensure_ascii=False, indent=2))
        return 0
    if args.recall:
        print(json.dumps({
            "query": args.recall,
            "recalled": recall_skills(args.recall, top=args.top or 3),
        }, ensure_ascii=False, indent=2))
        return 0

    project = Path(args.project) if args.project else None
    items, summary = scan_skills(args.root or None, args.user_only, project)

    # 技能健康体检
    if args.health:
        report = health_check(args.health, items, run_guard=not args.no_guard)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print_health(report)
        return 0 if report["verdict"] in ("healthy", "warning") else 2

    if args.kw:
        items = match_keywords(items, args.kw)

    profile = scan_project(project) if (args.profile or args.project or args.match or args.decompose) and project else None
    project_tokens: list[str] = []
    if profile:
        vocab_probe = build_vocab(items)
        for kw in profile["keywords"]:
            project_tokens += tokenize(kw, vocab_probe)
        seen_p = set()
        project_tokens = [t for t in project_tokens if not (t in seen_p or seen_p.add(t))]

    # 只输出项目画像（--profile 单独使用，不带 --match/--decompose）
    if args.profile and not args.match and not args.decompose:
        if args.json:
            print(json.dumps(profile, ensure_ascii=False, indent=2))
        else:
            print_profile(profile)
        return 0

    # 任务分解：每个子任务单独匹配
    if args.decompose:
        subs = decompose(args.decompose)
        payloads = []
        for sub in subs:
            tmp = argparse.Namespace(**vars(args))
            tmp.match = sub
            tmp.decompose = None
            payloads.append(build_match_payload(tmp, items, summary, profile, project_tokens, args.min_score))
        out = {
            "summary": summary,
            "original": args.decompose,
            "subtask_count": len(subs),
            "subtasks": [
                {"query": s, "results": p["results"], "query_tokens": p["query_tokens"]}
                for s, p in zip(subs, payloads)
            ],
        }
        if args.json:
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            print(f"# 复合任务拆成 {len(subs)} 个子任务：")
            for i, (s, p) in enumerate(zip(subs, payloads), 1):
                print(f"\n## 子任务 {i}: {s}（达标 {p['match_count']} 个：{p['tier_counts']}）")
                for x in p["results"]:
                    print(f"   - [{x['tier']:<7}] {x['name']:<34} {x['score']:>6}  {';'.join(x['reasons'][:3])}")
        return 0

    if args.match:
        payload = build_match_payload(args, items, summary, profile, project_tokens, args.min_score)
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"# 需求：{args.match}　最低分门槛：{args.min_score}")
            if not payload["results"]:
                print("没有匹配到足够相关的技能 —— 建议直接用自身能力完成，不要硬套技能。")
                return 0
            print(f"# 达标 {payload['match_count']} 个（core {payload['tier_counts'].get('core',0)} / "
                  f"support {payload['tier_counts'].get('support',0)} / backup {payload['tier_counts'].get('backup',0)}）")
            print(f"{'层级':<9}{'技能名':<40} {'来源':<10} {'分数':>6}  命中理由")
            print("-" * 132)
            for it in payload["results"]:
                print(f"[{it['tier']:<7}] {it['name'][:38]:<40} {it['source']:<10} {it['score']:>6}  " + "; ".join(it["reasons"]))
        return 0

    if args.names:
        for it in items:
            print(it["name"])
        return 0

    if args.json:
        print(json.dumps([clean_item(x, args.paths) for x in items], ensure_ascii=False, indent=2))
        return 0

    # 人类可读全量清单
    print(f"# 技能清单：扫描 {summary['scanned']} 个，去重后 {summary['unique']} 个，"
          f"移除重复 {summary['duplicates_removed']} 个")
    print("# 来源：" + ", ".join(f"{k}={v}" for k, v in summary["by_source"].items()))
    if profile:
        print("# 项目画像：" + (", ".join(f"{k}x{v}" for k, v in profile["project_types"].items()) or "未识别到明确类型"))
    print()
    print(f"{'技能名':<42} {'来源':<10} {'文件':>6} {'KB':>9}  显示名")
    print("-" * 130)
    for it in items:
        print(f"{it['name'][:40]:<42} {it['source']:<10} {it['files']:>6} {it['size_kb']:>9}  {it['display_name'][:40]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
