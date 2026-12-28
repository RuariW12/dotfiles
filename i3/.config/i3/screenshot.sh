#!/usr/bin/env bash
# Drag to select an area (or click a window). Copies it and saves a file.
dir=~/Pictures/screenshots
file=$dir/$(date +%F-%H%M%S).png
mkdir -p "$dir"

if ! maim -s -u -b 2 -c 0.88,0.32,0.48,1 "$file" 2>/dev/null; then
  rm -f "$file"      # cancelled
  exit
fi
xclip -selection clipboard -t image/png < "$file"
notify-send -a Screenshot -i "$file" "Screenshot copied" "Saved in Pictures/screenshots"
