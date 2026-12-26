#!/usr/bin/env bash
killall -q polybar
while pgrep -u $UID -x polybar >/dev/null; do sleep 0.2; done
for bar in top main side; do
  setsid polybar -q "$bar" -c ~/.config/polybar/config.ini >/tmp/polybar-$bar.log 2>&1 &
done
