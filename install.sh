#!/usr/bin/env bash
# install.sh — Cross-harness installer for Biz Analyst Pro (macOS / Linux)
set -euo pipefail

TARGET="${1:-claude}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="${SCRIPT_DIR}/.claude/skills/data-analysis"

if [[ ! -d "$SOURCE" ]]; then
  echo "Error: Skill folder not found at $SOURCE" >&2
  exit 1
fi

install_to() {
  local name="$1"
  local dest="$2"
  mkdir -p "$(dirname "$dest")"
  rm -rf "$dest"
  cp -R "$SOURCE" "$dest"
  echo "[OK] Installed biz-analyst-pro -> $dest ($name)"
}

case "$TARGET" in
  claude)      install_to "claude"      "$HOME/.claude/skills/biz-analyst-pro" ;;
  antigravity) install_to "antigravity" "$HOME/.agents/skills/biz-analyst-pro" ;;
  cursor)      install_to "cursor"      "$PWD/.cursor/skills/biz-analyst-pro" ;;
  codex)       install_to "codex"       "$HOME/.codex/skills/biz-analyst-pro" ;;
  gemini)      install_to "gemini"      "$HOME/.gemini/skills/biz-analyst-pro" ;;
  all)
    install_to "claude"      "$HOME/.claude/skills/biz-analyst-pro"
    install_to "antigravity" "$HOME/.agents/skills/biz-analyst-pro"
    install_to "cursor"      "$PWD/.cursor/skills/biz-analyst-pro"
    install_to "codex"       "$HOME/.codex/skills/biz-analyst-pro"
    install_to "gemini"      "$HOME/.gemini/skills/biz-analyst-pro"
    ;;
  *)
    echo "Usage: ./install.sh [claude|antigravity|cursor|codex|gemini|all]" >&2
    exit 1
    ;;
esac
