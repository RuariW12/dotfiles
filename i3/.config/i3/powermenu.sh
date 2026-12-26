#!/usr/bin/env bash
# Power menu: Lock, Log out, Sleep, Restart, Shut down
theme=~/.config/rofi/powermenu.rasi

item() { printf '%s\0icon\x1f%s\n' "$1" "$2"; }

menu() { rofi -no-config -dmenu -i -theme "$theme" "$@"; }

# Ask before anything that closes your apps
confirm() {
  local answer
  answer=$({ item "Cancel" window-close-symbolic; item "$1" "$2"; } |
    menu -mesg "$1?" -theme-str 'window { width: 340px; } listview { columns: 2; }')
  [[ $answer == "$1" ]]
}

choice=$({
  item "Lock"      system-lock-screen-symbolic
  item "Log out"   system-log-out-symbolic
  item "Sleep"     weather-clear-night-symbolic
  item "Restart"   system-reboot-symbolic
  item "Shut down" system-shutdown-symbolic
} | menu)

case $choice in
  "Lock")      loginctl lock-session ;;
  "Sleep")     systemctl suspend ;;
  "Log out")   confirm "Log out" system-log-out-symbolic && i3-msg exit ;;
  "Restart")   confirm "Restart" system-reboot-symbolic && systemctl reboot ;;
  "Shut down") confirm "Shut down" system-shutdown-symbolic && systemctl poweroff ;;
esac
