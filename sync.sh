#!/usr/bin/env bash
# Copy my current configs into this repo, check them for private info, then push
set -euo pipefail
repo=$(dirname "$(readlink -f "$0")")
cd "$repo"

for app in i3 polybar rofi picom alacritty nvim cheatsheet dunst; do
  [[ -d ~/.config/$app ]] || continue
  mkdir -p "$app/.config/$app"
  rsync -a --delete --delete-excluded \
    --exclude='.git' --exclude='__pycache__' --exclude='*.bak*' --exclude='*.v[0-9]*' \
    --exclude='*.log' --exclude='*.png' --exclude='*.jpg' --exclude='*.jpeg' --exclude='*.webp' \
    --exclude='.env*' --exclude='*.key' --exclude='*.pem' \
    ~/.config/"$app"/ "$app/.config/$app/"
done
mkdir -p polybar/.local/share/fonts
for font in NvimSplit ObsidianIcon ClaudeGhost; do
  cp ~/.local/share/fonts/$font.ttf polybar/.local/share/fonts/ 2>/dev/null || true
done
# shell/.bashrc is edited by hand, because the public copy leaves things out

git add -A
if git diff --cached --quiet; then
  echo "Already up to date"
  exit
fi

echo "Changes:"
git status --short
echo
if ! python3 scan.py; then
  echo "Nothing was pushed. Fix or remove those, then run this again."
  git reset -q
  exit 1
fi
echo
read -rp "Push these to GitHub? [y/N] " answer
if [[ $answer != [yY]* ]]; then
  git reset -q
  echo "Nothing was pushed"
  exit
fi
git commit -qm "${1:-Update configs}"
git push -q
echo "Pushed"
