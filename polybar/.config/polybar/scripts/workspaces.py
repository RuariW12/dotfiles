#!/usr/bin/env python3
# Workspace pills with app icons: workspaces.py FIRST LAST MAX_ICONS
import json, os, select, subprocess, sys, time

first, last, max_icons = map(int, sys.argv[1:4])
L, R = "\ue0b6", "\ue0b4"
RED, GRAY, URGENT = "#C2385F", "#3A3A40", "#FF5C5C"

# To add an app: part of its window class (lowercase) and an icon
ICONS = {
    "firefox": "%{F#FFA04D}\uf269%{F-}",
    "alacritty": "%{F#F9E2AF}\uf120%{F-}",
    "spotify": "%{F#3DDC78}\uf1bc%{F-}",
    "discord": "%{F#8C97FF}\uf1ff%{F-}",
    "code": "%{F#4DA8FF}\U000f0a1e%{F-}",
    "obsidian": "%{T5}%{F#B794FF}\ue000%{F-}%{T3}",
}
NVIM = "%{T4}%{F#3FA9F5}\ue000%{F#7FC94B}\ue001%{F-}%{T3}"
pids = {}

def i3(kind):
    out = subprocess.run(["i3-msg", "-t", kind], capture_output=True, text=True).stdout
    return json.loads(out)

def window_pid(win):
    if win not in pids:
        out = subprocess.run(["xprop", "-id", str(win), "_NET_WM_PID"],
                             capture_output=True, text=True).stdout
        value = out.split("=")[-1].strip()
        pids[win] = int(value) if value.isdigit() else None
    return pids[win]

def nvim_parents():
    """Every process that has nvim running somewhere inside it."""
    parent, found = {}, []
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{pid}/stat") as f:
                name, rest = f.read().split("(", 1)[1].rsplit(")", 1)
        except OSError:
            continue
        parent[int(pid)] = int(rest.split()[1])
        if name == "nvim":
            found.append(int(pid))
    result = set()
    for pid in found:
        while pid and pid not in result:
            result.add(pid)
            pid = parent.get(pid, 0)
    return result

def windows(node):
    if node.get("window"):
        yield node["window"], (node.get("window_properties", {}).get("class") or "").lower()
    for child in node["nodes"] + node["floating_nodes"]:
        yield from windows(child)

def app_icons():
    apps, stack, in_nvim = {}, [i3("get_tree")], nvim_parents()
    while stack:
        node = stack.pop()
        if node["type"] != "workspace":
            stack += node["nodes"]
            continue
        icons = apps.setdefault(node.get("num"), [])
        for win, cls in windows(node):
            icon = next((i for name, i in ICONS.items() if name in cls), None)
            if "alacritty" in cls and window_pid(win) in in_nvim:
                icon = NVIM
            if icon and icon not in icons:
                icons.append(icon)
    apps = {n: apps.get(n, []) for n in range(first, last + 1)}
    while sum(map(len, apps.values())) > max_icons:   # keep the bar from overflowing
        max(apps.values(), key=len).pop()
    return apps

def pill(num, icons, bg, fg):
    cap = lambda c: "%{T2}%{F" + bg + "}" + c + "%{F-}%{T-}"
    text = "  " + str(num) + "  "
    if icons:
        text += "%{T3}" + "  ".join(icons) + "%{T-}  "
    return ("%{A1:i3-msg workspace number " + str(num) + ":}" + cap(L)
            + "%{B" + bg + "}%{F" + fg + "}" + text + "%{F-}%{B-}" + cap(R) + "%{A}")

def draw(previous):
    try:
        open_ws = {w["num"]: w for w in i3("get_workspaces")}
        apps = app_icons()
    except (ValueError, KeyError):
        return previous
    pills = []
    for n in range(first, last + 1):
        w = open_ws.get(n)
        if w is None:      bg, fg = GRAY, "#77777F"    # empty
        elif w["urgent"]:  bg, fg = URGENT, "#18181B"
        elif w["focused"]: bg, fg = RED, "#FFFFFF"
        elif w["visible"]: bg, fg = GRAY, "#FFFFFF"
        else:              bg, fg = GRAY, "#D0D0D8"    # in use
        pills.append(pill(n, apps[n], bg, fg))
    line = " ".join(pills)
    if line != previous:
        print(line, flush=True)
    return line

line = ""
while True:
    events = subprocess.Popen(["i3-msg", "-t", "subscribe", "-m", '["workspace","window"]'],
                              stdout=subprocess.PIPE)
    fd = events.stdout.fileno()
    while True:
        line = draw(line)
        # Redraw on i3 events, and every 2 seconds to notice nvim opening or closing
        if select.select([fd], [], [], 2)[0] and not os.read(fd, 1 << 20):
            break
    time.sleep(1)
