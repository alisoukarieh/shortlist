#!/bin/zsh -l
# Double-click to talk to Claude in this folder.
cd "${0:A:h}" || exit 1
export PATH="$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"
if ! /usr/bin/python3 --version >/dev/null 2>&1; then
  echo "Your Mac needs one free tool from Apple. Press Install in the window that opens."
  echo "When it is done, double-click Start again."
  xcode-select --install 2>/dev/null
  exit 1
fi
if ! command -v claude >/dev/null; then
  echo "Install Claude Code first. Paste this line here and press Return, then double-click Start again:"
  echo "curl -fsSL https://claude.ai/install.sh | bash"
  exit 1
fi
clear
[[ -d "/Applications/Google Chrome.app" ]] && exec claude --chrome "Hello"
exec claude "Hello"
