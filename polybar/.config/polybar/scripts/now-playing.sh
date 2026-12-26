#!/bin/bash

player="spotify"
max_len=50

status=$(playerctl -p $player status 2>/dev/null)

if [ "$status" = "Playing" ] || [ "$status" = "Paused" ]; then
    artist=$(playerctl -p $player metadata artist 2>/dev/null)
    title=$(playerctl -p $player metadata title 2>/dev/null)
    output="$artist – $title"

    if [ "$status" = "Paused" ]; then
        output="⏸ $output"
    else
        output="♫ $output"
    fi

    if [ ${#output} -gt $max_len ]; then
        # Scroll: use a rotating window based on the current second
        output="$output   •   $output"
        offset=$(( $(date +%s%N | cut -c1-11) % (${#output} / 2) ))
        output="${output:$offset:$max_len}"
    fi

    echo "$output"
else
    echo ""
fi
