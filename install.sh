#!/usr/bin/env bash
# Lodestar installer — macOS / Linux / Git Bash
# Copies this skill into the detected skills directory, refuses to clobber edits,
# strips __pycache__, then verifies.
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
NAME="lodestar-task-orchestrator"
TARGET=""
PROJECT=0
DRY=0

usage() { echo "Usage: bash install.sh [--project] [--dest <dir>] [--dry-run]"; }
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project) PROJECT=1; shift ;;
    --dest) TARGET="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown arg: $1"; usage; exit 2 ;;
  esac
done

if [[ -z "$TARGET" ]]; then
  if [[ $PROJECT -eq 1 ]]; then
    TARGET="$PWD/.agents/skills"
  else
    # Ask the bundled detector for its recommended default.
    TARGET="$(python3 "$SRC/scripts/skill_paths.py" --install-targets 2>/dev/null \
      | python3 -c 'import sys,json; print(json.load(sys.stdin)["recommended_default"])' 2>/dev/null || true)"
    [[ -z "$TARGET" ]] && TARGET="$HOME/.agents/skills"
  fi
fi

DEST="$TARGET/$NAME"
echo "[*] Source     : $SRC"
echo "[*] Target     : $DEST"

if [[ $DRY -eq 1 ]]; then
  echo "[dry-run] No files written."
  exit 0
fi

if [[ -e "$DEST" ]]; then
  echo "[!] Destination exists: $DEST"
  if [[ -f "$DEST/.lodestar-installed" ]]; then
    echo "[*] Previous managed install detected — backing up to $DEST.bak"
    rm -rf "$DEST.bak" 2>/dev/null || true
    mv "$DEST" "$DEST.bak"
  else
    echo "[x] Refusing to overwrite a directory that may contain your edits."
    echo "    Move it aside manually, or delete it, then re-run."
    exit 3
  fi
fi

mkdir -p "$TARGET"
cp -R "$SRC" "$DEST"
echo "$NAME" > "$DEST/.lodestar-installed"
find "$DEST" -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

echo "[*] Verifying..."
python3 -m py_compile "$DEST/scripts/"*.py || python -m py_compile "$DEST/scripts/"*.py
echo "[✓] Installed to $DEST"
echo "    Verify: python3 $DEST/scripts/scan_skills.py --health $DEST"
echo "    Use: @$NAME  or say '用 Lodestar 帮我做…'"
