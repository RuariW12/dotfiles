#!/usr/bin/env python3
# Claude Code runs this on each event. It saves the status for the bar to read.
import json, os, pathlib, re, subprocess, sys, time

try:
    event = json.load(sys.stdin)
except ValueError:
    sys.exit()
name = event.get("hook_event_name", "")
if event.get("agent_id"):          # helpers working for the main session
    sys.exit()

folder = pathlib.Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / "claude-ghost"
folder.mkdir(mode=0o700, exist_ok=True)
file = folder / (re.sub(r"[^\w-]", "", event.get("session_id", "")) + ".json")
if name == "SessionEnd":
    file.unlink(missing_ok=True)
    sys.exit()

try:
    info = json.loads(file.read_text())
except (OSError, ValueError):
    info = {}

QUESTIONS = {"AskUserQuestion", "ExitPlanMode"}
state = {
    "SessionStart": "idle", "Interrupt": "idle", "Stop": "done",
    "UserPromptSubmit": "working", "PreToolUse": "working",
    "PostToolUse": "working", "PostToolUseFailure": "working",
    "PermissionRequest": "needs", "Notification": "needs", "StopFailure": "error",
}.get(name)
if name == "PreToolUse" and event.get("tool_name") in QUESTIONS:
    state = "needs"
if not state:
    sys.exit()

def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=2).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""

def tree():
    try:
        stack = [json.loads(run("i3-msg", "-t", "get_tree"))]
    except ValueError:
        return
    while stack:
        node = stack.pop()
        yield node
        stack += node["nodes"] + node["floating_nodes"]

def ancestors():
    pid = os.getppid()
    while pid > 1:
        try:
            text = pathlib.Path(f"/proc/{pid}/stat").read_text()
        except OSError:
            return
        yield pid, text.split("(", 1)[1].rsplit(")", 1)[0]
        pid = int(text.rsplit(")", 1)[1].split()[1])

# Find Claude's process and the window it's in, once per session
if "pid" not in info:
    chain = list(ancestors())
    info["pid"] = next((p for p, c in chain if c not in {"sh", "bash", "dash", "zsh", "env"}), 0)
    ids = {p for p, _ in chain}
    for node in tree():
        if node.get("window"):
            pid = run("xprop", "-id", str(node["window"]), "_NET_WM_PID").split("=")[-1].strip()
            if pid.isdigit() and int(pid) in ids:
                info["con"] = node["id"]

def focused():
    return any(n["focused"] and n["id"] == info.get("con") for n in tree())

before = info.get("state")
if state != before:
    info.update(state=state, since=time.time())
temp = file.with_suffix(".tmp")
temp.write_text(json.dumps(info))
temp.replace(file)

# Pop up a notification, unless you're already looking at that window
messages = {"done": "Finished", "needs": "Needs your input", "error": "Stopped by an error"}
if state in messages and state != before and not focused():
    project = pathlib.Path(event.get("cwd", "")).name or "Claude Code"
    pose = {"done": "done", "needs": "needs-you", "error": "error"}[state]
    icon = pathlib.Path.home() / f".config/polybar/ghost/sudo-art/sudo-{pose}.png"
    run("notify-send", "-a", "Claude Code", "-u", "normal", "-t", "8000",
        *(["-i", str(icon)] if icon.exists() else []),
        f"Claude: {messages[state]}", project)
