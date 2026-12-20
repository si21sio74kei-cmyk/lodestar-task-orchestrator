#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
github_skill.py — GitHub Skill 检索 / 审查 / 部署器

配合 Lodestar（任务编排元技能）阶段 3 使用。
本地技能库不足时，从 GitHub 搜现成 Agent Skill，做安全审查后部署到
当前 Agent 的技能库（自动探测，可用 --dest 或环境变量 LODESTAR_SKILLS_HOME 指定）。

用法:
  python github_skill.py search "frontend design system" --limit 10
  python github_skill.py search "prompt engineering" --json
  python github_skill.py inspect owner/repo
  python github_skill.py install owner/repo --dry-run
  python github_skill.py install owner/repo --skill skills/foo --name my-foo
  python github_skill.py install owner/repo --skill skills/foo --dest "~/.agents/skills"

安全设计:
  - 只用 GitHub 公开 API 读取，不做任何写操作到远端
  - 下载前检查体积、路径穿越、SKILL.md frontmatter
  - 扫描危险命令(rm -rf / curl|bash / eval / shell=True 等)，默认拦截(--force 可覆盖但会警告)
  - 拒绝覆盖已存在技能，除非 --overwrite
"""

import argparse
import io
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False  # 零依赖兜底：用标准库 urllib 完成 GET/下载

import urllib.request
import urllib.error
from urllib.parse import urlencode

from skill_paths import detect_user_skill_home, PYTHON

API = "https://api.github.com"
DEFAULT_DEST = detect_user_skill_home()
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "lodestar-task-orchestrator",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"

# 危险模式：命中即安全审查告警，默认阻断安装
DANGEROUS = [
    (r"rm\s+-rf?\s+[/~](\s|$)", "根目录删除 rm -rf /"),
    (r"curl[^\n]*\|\s*(ba)?sh", "管道执行远程脚本 curl|bash"),
    (r"wget[^\n]*\|\s*(ba)?sh", "管道执行远程脚本 wget|bash"),
    (r"\beval\s*\(", "动态执行 eval()"),
    (r"shell\s*=\s*True", "subprocess shell=True"),
    (r"os\.system\s*\(", "os.system 调用"),
    (r"(?i)del\s+/[fs]\s+[a-z]:\\?\s*$", "Windows 强制删除 del /f /s"),
    (r"format\s+[a-z]:", "磁盘格式化"),
    (r"chmod\s+777", "放宽文件权限"),
    (r"(?i)api[_-]?key\s*=\s*['\"][A-Za-z0-9]{20,}", "疑似硬编码密钥"),
]
MAX_FILE_BYTES = 2 * 1024 * 1024      # 单文件 2MB
MAX_TOTAL_BYTES = 30 * 1024 * 1024    # 技能目录 30MB


class _Resp:
    """统一响应封装：屏蔽 requests / urllib 差异。"""
    def __init__(self, status, body: bytes):
        self.status_code = status
        self._body = body
        self.text = body.decode("utf-8", errors="replace")
    def json(self):
        return json.loads(self._body)
    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")
    def iter_content(self, chunk_size=64 * 1024):
        for i in range(0, len(self._body), chunk_size):
            yield self._body[i:i + chunk_size]


def _get(url, params=None, timeout=20):
    full = f"{url}?{urlencode(params)}" if params else url
    try:
        if HAS_REQUESTS:
            r = requests.get(url, headers=HEADERS, params=params, timeout=timeout)
            resp = _Resp(r.status_code, r.content)
        else:
            req = urllib.request.Request(full, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as fh:
                resp = _Resp(fh.status, fh.read())
        if resp.status_code == 403 and "rate limit" in resp.text.lower():
            sys.stderr.write("[!] GitHub API 限流。设置 GITHUB_TOKEN 可提高限额。\n")
        resp.raise_for_status()
        return resp
    except Exception as e:
        sys.stderr.write(f"[x] 请求失败: {e}\n")
        return None


def _download(url, timeout=60):
    """下载二进制（zip），返回字节；失败返回 None。"""
    try:
        if HAS_REQUESTS:
            r = requests.get(url, headers=HEADERS, timeout=timeout, stream=True)
            r.raise_for_status()
            buf = io.BytesIO()
            total = 0
            for chunk in r.iter_content(64 * 1024):
                total += len(chunk)
                if total > 150 * 1024 * 1024:
                    sys.stderr.write("[x] 仓库 zip 超过 150MB，拒绝下载\n")
                    return None
                buf.write(chunk)
            return buf.getvalue()
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=timeout) as fh:
            data = fh.read(150 * 1024 * 1024 + 1)
        if len(data) > 150 * 1024 * 1024:
            sys.stderr.write("[x] 仓库 zip 超过 150MB，拒绝下载\n")
            return None
        return data
    except Exception as e:
        sys.stderr.write(f"[x] 下载失败: {e}\n")
        return None


# ---------------- search ----------------
def cmd_search(args):
    q = args.query
    if args.skill_only:
        q += " agent skill SKILL.md in:name,description,readme"
    r = _get(f"{API}/search/repositories",
             params={"q": q, "sort": "stars", "order": "desc", "per_page": args.limit})
    if r is None:
        return 2
    data = r.json()
    items = data.get("items", [])
    if args.json:
        print(json.dumps({"total_count": data.get("total_count"), "items": [
            {"full_name": it["full_name"], "stars": it["stargazers_count"],
             "description": it.get("description"), "url": it["html_url"],
             "updated": it.get("pushed_at")} for it in items]}, ensure_ascii=False, indent=2))
        return 0
    print(f"找到 {data.get('total_count', 0)} 个仓库，显示前 {len(items)} 个：\n")
    for i, it in enumerate(items, 1):
        desc = (it.get("description") or "").replace("\n", " ")[:90]
        print(f"{i:2d}. {it['full_name']}  ★{it['stargazers_count']}")
        print(f"    {desc}")
        print(f"    {it['html_url']}\n")
    print(f"下一步: {PYTHON} github_skill.py inspect owner/repo  # 看里面有哪些 Skill")
    return 0


# ---------------- inspect ----------------
def _default_branch(full_name):
    r = _get(f"{API}/repos/{full_name}")
    if r is None:
        return "main"
    return r.json().get("default_branch", "main")


def _list_tree(full_name, branch):
    r = _get(f"{API}/repos/{full_name}/git/trees/{branch}", params={"recursive": "1"})
    if r is None:
        return []
    return r.json().get("tree", [])


def cmd_inspect(args):
    full = args.repo.strip("/")
    branch = args.branch or _default_branch(full)
    tree = _list_tree(full, branch)
    if not tree:
        sys.stderr.write("[!] 未取到仓库文件树（可能是空仓库或路径错误）\n")
        return 2
    skill_files = [t["path"] for t in tree
                   if t.get("type") == "blob" and t["path"].endswith("SKILL.md")]
    total = sum(t.get("size", 0) for t in tree if t.get("type") == "blob")
    print(f"仓库: {full}  分支: {branch}  文件: {len(tree)}  总体积: {total/1024:.0f}KB")
    print(f"发现 {len(skill_files)} 个 SKILL.md：\n")
    for p in skill_files[:args.limit]:
        parent = str(Path(p).parent).replace("\\", "/")
        print(f"  {parent}  (--skill \"{parent}\")")
    if not skill_files:
        print("  [!] 没有标准 SKILL.md —— 可能不是 Agent Skill 仓库")
    return 0


# ---------------- 安全审查 ----------------
def _parse_frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if mm:
            fm[mm.group(1)] = mm.group(2).strip().strip("'\"")
    return fm


def audit_skill_dir(root, skill_dir):
    """审查本地已解压的技能目录，返回 (level, findings, skill_md_path)。"""
    findings = []
    level = "PASS"
    skill_md = None

    for path in skill_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(skill_dir).as_posix()
        if ".." in rel or path.is_symlink():
            findings.append(("BLOCK", f"路径穿越/符号链接: {rel}"))
            level = "BLOCK"
            continue
        size = path.stat().st_size
        if size > MAX_FILE_BYTES:
            findings.append(("WARN", f"文件偏大 {size/1024:.0f}KB: {rel}"))
            if level == "PASS":
                level = "WARN"
        if path.name == "SKILL.md":
            skill_md = path
            txt = path.read_text(encoding="utf-8", errors="replace")
            fm = _parse_frontmatter(txt)
            if not fm:
                findings.append(("BLOCK", "SKILL.md 缺少 YAML frontmatter"))
                level = "BLOCK"
            else:
                missing = [k for k in ("name", "description") if not fm.get(k)]
                if missing:
                    findings.append(("BLOCK", f"SKILL.md frontmatter 缺字段: {', '.join(missing)}"))
                    level = "BLOCK"
                else:
                    findings.append(("PASS", f"frontmatter OK: name={fm['name']}"))
        # 只扫文本类文件的危险命令
        if path.suffix.lower() in {".py", ".sh", ".js", ".ts", ".ps1", ".bat", ".cmd", ".md", ""}:
            txt = path.read_text(encoding="utf-8", errors="replace")
            for pat, label in DANGEROUS:
                if re.search(pat, txt, re.M):
                    findings.append(("BLOCK", f"危险模式[{label}] 命中: {rel}"))
                    level = "BLOCK"
    total = sum(p.stat().st_size for p in skill_dir.rglob("*") if p.is_file())
    if total > MAX_TOTAL_BYTES:
        findings.append(("WARN", f"技能目录总体积 {total/1024/1024:.1f}MB 超过 {MAX_TOTAL_BYTES//1024//1024}MB"))
        if level == "PASS":
            level = "WARN"
    if skill_md is None:
        findings.append(("BLOCK", "未找到 SKILL.md"))
        level = "BLOCK"
    return level, findings, skill_md


def _print_audit(level, findings):
    icons = {"PASS": "✓", "WARN": "!", "BLOCK": "✗"}
    for lv, msg in findings:
        print(f"  [{icons[lv]}] {lv}: {msg}")
    print(f"\n  审查结论: {level}")


# ---------------- install ----------------
def cmd_install(args):
    full = args.repo.strip("/")
    if "/" not in full:
        sys.stderr.write("[x] repo 格式应为 owner/repo\n")
        return 2
    branch = args.branch or _default_branch(full)

    # 下载 zip
    url = f"https://codeload.github.com/{full}/zip/refs/heads/{branch}"
    sys.stderr.write(f"[*] 下载 {full}@{branch} ...\n")
    payload = _download(url)
    if payload is None:
        return 2
    buf = io.BytesIO(payload)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        try:
            with zipfile.ZipFile(buf) as z:
                for member in z.namelist():
                    p = (tmp / member).resolve()
                    if not str(p).startswith(str(tmp.resolve())):
                        sys.stderr.write(f"[x] zip 含路径穿越: {member}\n")
                        return 2
                z.extractall(tmp)
        except (zipfile.BadZipFile, OSError) as e:
            sys.stderr.write(f"[x] 解压失败: {e}\n")
            return 2

        roots = [d for d in tmp.iterdir() if d.is_dir()]
        if not roots:
            sys.stderr.write("[x] 压缩包内无目录\n")
            return 2
        repo_root = roots[0]

        # 定位要装的技能目录
        if args.skill:
            candidate = repo_root / args.skill
        else:
            # 自动找第一个含 SKILL.md 的目录
            found = list(repo_root.rglob("SKILL.md"))
            if not found:
                sys.stderr.write("[x] 仓库内没有 SKILL.md，用 --skill 指定路径或换个仓库\n")
                return 2
            candidate = found[0].parent
            args.skill = candidate.relative_to(repo_root).as_posix()
            sys.stderr.write(f"[*] 自动定位到: {args.skill}\n")
        if not candidate.exists():
            sys.stderr.write(f"[x] 技能路径不存在: {args.skill}\n")
            return 2

        level, findings, skill_md = audit_skill_dir(repo_root, candidate)
        print(f"\n=== 安全审查: {args.skill} ===")
        _print_audit(level, findings)

        if level == "BLOCK" and not args.force:
            sys.stderr.write("\n[x] 安全审查未通过，已中止。确认无风险后加 --force 强制安装。\n")
            return 3
        if level == "WARN" and not args.yes:
            sys.stderr.write("\n[!] 有告警项。确认继续请加 --yes。\n")
            return 3

        # 确定本地名
        fm = _parse_frontmatter(skill_md.read_text(encoding="utf-8", errors="replace")) or {}
        local_name = args.name or fm.get("name") or candidate.name
        # 清理非法字符
        local_name = re.sub(r'[<>:"/\\|?*\s]+', '-', local_name).strip('-') or candidate.name

        dest_root = Path(args.dest).expanduser() if args.dest else DEFAULT_DEST
        dest_root.mkdir(parents=True, exist_ok=True)
        target = dest_root / local_name
        if target.exists() and not args.overwrite:
            sys.stderr.write(f"[x] 目标已存在: {target}  加 --overwrite 覆盖\n")
            return 4

        if args.dry_run:
            print(f"\n[dry-run] 将安装到: {target}")
            print("[dry-run] 未写入任何文件。")
            return 0

        if target.exists():
            backup = target.with_name(target.name + ".bak")
            if backup.exists():
                shutil.rmtree(backup)
            shutil.move(str(target), str(backup))
            print(f"[*] 旧版本备份到: {backup}")
        shutil.copytree(candidate, target)
        print(f"\n[✓] 已部署: {target}")
        print(f"    技能名: {local_name}")
        print(f"    验证: {PYTHON} {Path(__file__).with_name('scan_skills.py')} --health {local_name}")
        print(f"    使用: 在对话中直接 @ {local_name}")
        return 0


def main():
    p = argparse.ArgumentParser(description="GitHub Skill 检索/审查/部署器")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="搜索 GitHub 上的 skill 仓库")
    s.add_argument("query", help="搜索关键词")
    s.add_argument("--limit", type=int, default=10)
    s.add_argument("--skill-only", action="store_true", help="只找含 SKILL.md 的 skill 仓库")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_search)

    i = sub.add_parser("inspect", help="查看仓库里有哪些 SKILL.md")
    i.add_argument("repo", help="owner/repo")
    i.add_argument("--branch", default=None)
    i.add_argument("--limit", type=int, default=30)
    i.set_defaults(func=cmd_inspect)

    n = sub.add_parser("install", help="安全审查并部署 skill 到本地")
    n.add_argument("repo", help="owner/repo")
    n.add_argument("--skill", default=None, help="仓库内 skill 目录路径；省略则自动定位")
    n.add_argument("--name", default=None, help="本地技能名；默认用 frontmatter 的 name")
    n.add_argument("--dest", default=None,
                   help=f"目标技能根目录；默认自动探测（当前为 {DEFAULT_DEST}）")
    n.add_argument("--branch", default=None)
    n.add_argument("--dry-run", action="store_true", help="只审查不安装")
    n.add_argument("--force", action="store_true", help="忽略 BLOCK 审查结果（慎用）")
    n.add_argument("--yes", action="store_true", help="忽略 WARN 确认")
    n.add_argument("--overwrite", action="store_true", help="覆盖已存在的同名技能")
    n.set_defaults(func=cmd_install)

    args = p.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
