#!/usr/bin/env python3
# claude-ghost.py        animate the ghost in the top bar
# claude-ghost.py jump   go to the window that needs you
import json, os, pathlib, subprocess, sys, time

folder = pathlib.Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / "claude-ghost"
FRAMES = {   # color, seconds per frame, frames (ghost + extra)
    "idle":    ("#8F87A8", 1.0,  ["\ue104\ue10d", "\ue105\ue10e", "\ue104\ue10f", "\ue105\ue110"]),
    "working": ("#D9CCFF", 0.25, ["\ue100\ue10a", "\ue101\ue10b", "\ue102\ue10c", "\ue103\ue10d"]),
    "done":    ("#7FE0A0", 0.35, ["\ue108\ue112", "\ue109\ue113"]),
    "needs":   ("#F9D66B", 0.35, ["\ue106\ue111", "\ue107\ue10d"]),
    "error":   ("#FF6B6B", 0.2,  ["\ue114\ue111", "\ue115\ue111", "\ue114\ue10d", "\ue115\ue10d"]),
}
ORDER = ["error", "needs", "done", "working", "idle"]   # most important first

def sessions():
    found = []
    for f in folder.glob("*.json"):
        try:
            s = json.loads(f.read_text())
            s["state"], s["since"]
        except (OSError, ValueError, KeyError):
            continue
        if not os.path.exists(f"/proc/{s.get('pid')}"):   # Claude was closed
            f.unlink(missing_ok=True)
            continue
        found.append((f, s))
    return sorted(found, key=lambda x: (ORDER.index(x[1]["state"]), -x[1]["since"]))

if sys.argv[1:] == ["jump"]:
    for f, s in sessions():
        if s.get("con"):
            subprocess.run(["i3-msg", f"[con_id={s['con']}] focus"], capture_output=True)
            break
    sys.exit()

def focused_window():
    try:
        out = subprocess.run(["i3-msg", "-t", "get_tree"], capture_output=True, text=True).stdout
        stack = [json.loads(out)]
    except (OSError, ValueError):
        return None
    while stack:
        node = stack.pop()
        if node["focused"]:
            return node["id"]
        stack += node["nodes"] + node["floating_nodes"]

frame, last_state, looked = 0, None, 0.0
while True:
    now, active = time.time(), sessions()
    state = active[0][1]["state"] if active else "idle"

    # Once you've looked at a finished session for a few seconds, he goes to sleep
    if state in ("done", "error") and now - looked > 1:
        looked, window = now, focused_window()
        for f, s in active:
            if s["state"] in ("done", "error") and s.get("con") == window and now - s["since"] > 4:
                f.write_text(json.dumps({**s, "state": "idle"}))

    if state != last_state:
        frame, last_state = 0, state
    color, delay, frames = FRAMES[state]
    print("%{F" + color + "}" + frames[frame % len(frames)] + "%{F-}", flush=True)
    frame += 1
    for _ in range(round(delay / 0.25) or 1):     # react quickly even while asleep
        time.sleep(min(delay, 0.25))
        latest = sessions()
        if (latest[0][1]["state"] if latest else "idle") != state:
            break
