#!/bin/sh
xrandr --output HDMI-0 --off \
  --output DP-0 --primary --mode 2560x1440 --rate 240 --pos 0x240 --rotate normal \
  --output DP-2 --mode 1920x1080 --rate 165 --pos 2560x0 --rotate left
exit 0
