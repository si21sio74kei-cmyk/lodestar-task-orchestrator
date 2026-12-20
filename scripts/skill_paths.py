#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
skill_paths.py — 跨平台、跨 Agent 的技能目录自动探测层。

这是 Lodestar 能"一次编写、到处运行"的核心：不硬编码任何用户的路径，
而是根据当前运行的 Agent 平台自动发现技能库位置。

设计原则
--------
1. **零配置**：默认探测所有主流 Agent 的技能目录，哪个存在就用哪个。
2. **相对路径**：本技能目录由 __file__ 自定位，不依赖 SKILL.md 里写绝对路径。
3. **环境变量可覆盖**：高级用户可用环境变量精确指定，优先级最高。
4. **自动探测 > 猜测**：只把"真实存在"的目录纳入扫描，不凭空假设。

支持的环境变量
--------------
LODESTAR_SKILLS_HOME    用户级技能库路径（可多个，用系统路径分隔符分隔）
LODESTAR_SKILLS_PROJECT 项目级技能库相对路径（默认自动探测 .workbuddy/skills 等）
LODESTAR_HOME           强制指定本技能所在目录（一般无需设置，脚本自定位）

被扫描的平台 / 技能库（均以各平台 2026-12 官方文档为准）
------------------------------------------------------
WorkBuddy        ~/.workbuddy/skills,          <项目>/.workbuddy/skills
Claude Code      ~/.claude/skills,             <项目>/.claude/skills
Gemini CLI       ~/.gemini/skills,             <项目>/.gemini/skills
Google Antigravity ~/.gemini/config/skills,    <项目>/.agents/skills
OpenAI Codex     ~/.agents/skills（现行标准）, <项目>/.agents/skills
Cursor           ~/.cursor/skills,             <项目>/.cursor/skills
OpenCode         ~/.config/opencode/skills,    <项目>/.opencode/skills
DeepSeek Harness ~/.dsh/skills,                <项目>/.dsh/skills
通用标准         ~/.agents/skills,             <项目>/.agents/skills

关键洞察：.agents/skills 是跨客户端通用标准（Codex/Cursor/OpenCode/DSH/Antigravity
都认），一份技能放那里可覆盖大多数平台；Claude Code 官方不认，需单独放 .claude/skills。
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HOME = Path.home()

# 当前解释器（用于子进程调用，跨平台避免 python3 占位符问题）
PYTHON = sys.executable or "python3"

# 本技能目录：由文件路径自定位，绝不硬编码
SKILL_DIR = Path(
    os.environ.get("LODESTAR_HOME", Path(__file__).resolve().parent.parent)
).expanduser().resolve()

# 来源优先级：数字越小越优先保留（同名去重时）
SOURCE_PRIORITY = {
    "project": 0,
    "user": 1,
    "custom": 1,
    "plugin": 2,
    "builtin": 3,
    "native": 4,
    "reference": 5,
}

# 用户级技能库候选（相对 HOME）。顺序 = 优先级。
USER_SKILL_CANDIDATES = [
    Path(".workbuddy") / "skills",            # WorkBuddy
    Path(".claude") / "skills",               # Claude Code
    Path(".gemini") / "config" / "skills",    # Google Antigravity App（全局，优先）
    Path(".gemini") / "skills",               # Gemini CLI / Antigravity CLI
    Path(".dsh") / "skills",                  # DeepSeek Harness
    Path(".cursor") / "skills",               # Cursor
    Path(".config") / "opencode" / "skills",  # OpenCode
    Path(".agents") / "skills",               # Agent Skills 通用标准（Codex/Cursor/OpenCode/DSH）
]

# 项目级技能库候选（相对项目根目录）。顺序 = 优先级。
PROJECT_SKILL_CANDIDATES = [
    Path(".workbuddy") / "skills",            # WorkBuddy
    Path(".claude") / "skills",               # Claude Code
    Path(".agents") / "skills",               # 通用标准（Codex/Cursor/OpenCode/DSH/Antigravity）
    Path(".dsh") / "skills",                  # DeepSeek Harness
    Path(".gemini") / "skills",               # Gemini CLI
    Path(".cursor") / "skills",               # Cursor
    Path(".opencode") / "skills",             # OpenCode
    Path(".agent") / "skills",                # 旧版 Antigravity 兼容
]

# 内置 / 插件技能库候选（相对 HOME）。(source, 路径, 扫描模式)
BUILTIN_CANDIDATES = [
    ("builtin", Path(".workbuddy") / "plugins" / "cache" / "workbuddy-builtin", "recursive"),
    ("plugin", Path(".workbuddy") / "plugins" / "cache" / "workbuddy-connector-plugins-official", "recursive"),
    ("builtin", Path(".gemini") / "antigravity" / "builtin" / "skills", "shallow"),
]


def _split_env_paths(value: str) -> list[Path]:
    """按系统路径分隔符拆环境变量值，过滤空项，展开 ~。"""
    if not value or not value.strip():
        return []
    out: list[Path] = []
    for part in value.split(os.pathsep):
        part = part.strip().strip('"\'')
        if part:
            out.append(Path(part).expanduser())
    return out


def env_user_roots() -> list[Path]:
    """环境变量指定的用户技能库（最高优先级）。"""
    return _split_env_paths(os.environ.get("LODESTAR_SKILLS_HOME", ""))


def detect_user_skill_home() -> Path | None:
    """探测第一个存在的用户级技能库，用作 github_skill.py 默认安装目标。"""
    env = env_user_roots()
    if env:
        return env[0]
    for rel in USER_SKILL_CANDIDATES:
        p = HOME / rel
        if p.is_dir():
            return p
    # 都没有：给一个中性的通用标准路径（安装时会自动创建）
    return HOME / ".agents" / "skills"


def discover_roots(project: Path | None = None) -> list[tuple[str, Path, str]]:
    """返回 (source, 路径, 扫描模式) 列表，只含真实存在的目录。

    环境变量覆盖优先；随后按 project / user / builtin 顺序探测。
    """
    roots: list[tuple[str, Path, str]] = []

    # 1) 环境变量指定的用户技能库（custom，最高优先）
    for p in env_user_roots():
        if p.is_dir():
            roots.append(("custom", p, "auto"))

    # 2) 项目级技能库
    if project:
        env_proj = os.environ.get("LODESTAR_SKILLS_PROJECT", "").strip().strip('"\'')
        candidates = [Path(env_proj)] if env_proj else PROJECT_SKILL_CANDIDATES
        for rel in candidates:
            p = (project / rel).resolve() if not rel.is_absolute() else rel
            if p.is_dir():
                roots.append(("project", p, "auto"))
                break  # 项目级只取第一个命中的目录，避免重复

    # 3) 用户级技能库（自动探测全部存在的，兼容多 Agent 共存）
    seen: set[str] = set()
    for rel in USER_SKILL_CANDIDATES:
        p = HOME / rel
        key = str(p).lower()
        if key in seen or not p.is_dir():
            continue
        seen.add(key)
        roots.append(("user", p, "shallow"))

    # 4) 内置 / 插件技能库
    for source, rel, mode in BUILTIN_CANDIDATES:
        p = HOME / rel
        if p.is_dir():
            roots.append((source, p, mode))

    return roots


def is_junction(path: str | Path) -> bool:
    """判断是否为软链/junction（Windows 用 ctypes，Unix 用 islink）。"""
    try:
        p = Path(path)
        if p.is_symlink():
            return True
    except Exception:
        pass
    try:
        if os.name == "nt":
            import ctypes
            a = ctypes.windll.kernel32.GetFileAttributesW(str(path))
            return a != -1 and bool(a & 0x400)  # FILE_ATTRIBUTE_REPARSE_POINT
    except Exception:
        pass
    return False


def describe() -> dict:
    """输出当前探测结果，便于 --doctor 自检。"""
    return {
        "home": str(HOME),
        "skill_dir": str(SKILL_DIR),
        "python": PYTHON,
        "env_skills_home": os.environ.get("LODESTAR_SKILLS_HOME", ""),
        "detected_user_skill_home": str(detect_user_skill_home()),
    }


def install_targets() -> dict:
    """输出"装到哪"的清单：已探测到的真实路径 + 各平台标准路径（含未安装的）。

    给安装脚本和 Agent 用：告诉它们把技能文件夹放到哪些位置才能被各平台发现。
    """
    existing = [str(p) for _, p, _ in discover_roots() if p.is_dir()]
    return {
        "detected_existing": existing,
        "user_standard": {
            "WorkBuddy": str(HOME / ".workbuddy" / "skills"),
            "Claude Code": str(HOME / ".claude" / "skills"),
            "Gemini CLI": str(HOME / ".gemini" / "skills"),
            "Antigravity": str(HOME / ".gemini" / "config" / "skills"),
            "Codex": str(HOME / ".agents" / "skills"),
            "Cursor": str(HOME / ".cursor" / "skills"),
            "OpenCode": str(HOME / ".config" / "opencode" / "skills"),
            "DeepSeek Harness": str(HOME / ".dsh" / "skills"),
            "Universal (.agents)": str(HOME / ".agents" / "skills"),
        },
        "recommended_default": str(detect_user_skill_home()),
    }


if __name__ == "__main__":
    import json
    import argparse
    ap = argparse.ArgumentParser(description="跨平台技能库探测 / 安装目标查询")
    ap.add_argument("--install-targets", action="store_true",
                    help="输出各平台标准技能目录 + 已探测到的真实路径")
    ns = ap.parse_args()
    if ns.install_targets:
        print(json.dumps(install_targets(), ensure_ascii=False, indent=2))
    else:
        print(json.dumps({"roots": [{"source": s, "path": str(p), "mode": m}
                                     for s, p, m in discover_roots()] + [describe()]},
                         ensure_ascii=False, indent=2))
