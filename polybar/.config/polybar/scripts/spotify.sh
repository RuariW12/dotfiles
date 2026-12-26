#!/usr/bin/env bash
# Shows the Spotify song, with clickable play/pause and next
sep=$'\x1f'
red='%{F#E0527A}'
end='%{F-}'
logo=$'\uf1bc'; play=$'\uf04b'; pause=$'\uf04c'; next=$'\uf051'

short() { if (( ${#1} > $2 )); then echo "${1:0:$2}..."; else echo "$1"; fi; }

playerctl -p spotify -F metadata \
  --format "{{status}}${sep}{{title}}${sep}{{artist}}" 2>/dev/null |
while IFS="$sep" read -r status title artist; do
  if [[ -z $title ]]; then echo ""; continue; fi
  [[ $status == Playing ]] && btn=$pause || btn=$play
  text="$(short "$title" 40) - $(short "$artist" 25)"
  text=${text//%\{/% \{}
  echo "%{F#3DDC78}${logo}${end}  ${text}   %{A1:playerctl -p spotify play-pause:}${red} ${btn} ${end}%{A} %{A1:playerctl -p spotify next:}${red} ${next} ${end}%{A}"
done
