#!/usr/bin/env bash
if command -v cinnamon-settings >/dev/null; then
  exec cinnamon-settings network
fi
exec nm-connection-editor
