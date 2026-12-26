#!/usr/bin/env bash
pkill picom
xrandr --output HDMI-0 --off \
  --output DP-0 --primary --mode 2560x1440 --rate 240 --pos 0x240 --rotate normal \
  --output DP-2 --mode 1920x1080 --rate 165 --pos 2560x0 --rotate left
sleep 1
feh --bg-fill ~/Pictures/backgrounds/shift-10.png
picom --config ~/.config/picom/picom.conf --log-file /tmp/picom.log -b
bash ~/.config/polybar/launch.sh
