#!/usr/bin/env python3
"""Look for private info in this repo. Possible secrets are never printed."""
import getpass, os, pathlib, pwd, re, socket, subprocess, sys

def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""

# Personal terms are looked up on this computer, so none are written in this file
personal = {getpass.getuser(), socket.gethostname(), run("git", "config", "--global", "user.email")}
personal |= set(run("git", "config", "--global", "user.name").split())
personal |= set(re.split(r"[\s,]+", pwd.getpwuid(os.getuid()).pw_gecos))
wifi = {l.split(":")[0] for l in run("nmcli", "-t", "-f", "NAME,TYPE", "connection").splitlines()
        if "wireless" in l}
word = lambda terms: re.compile("|".join(rf"(?<![A-Za-z]){re.escape(t)}(?![A-Za-z])"
                                         for t in terms if len(t) > 2) or r"(?!)", re.I)

SECRET = re.compile(r"gh[pousr]_\w{20,}|github_pat_\w+|sk-[\w-]{20,}|AKIA[0-9A-Z]{16}|xox[abp]-|"
                    r"glpat-|hf_\w{20,}|AIza[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY|://[^/\s:]+:[^@\s]+@|"
                    r"(?i:(password|passwd|secret|token|api[_-]?key|access[_-]?key)\w*['\"]?\s*[=:]\s*['\"]?[^\s'\"$]{6,})")
CHECKS = {
    "name / username / computer name": word(personal),
    "wifi network": word(wifi),
    "home folder path": re.compile(r"/home/\w+"),
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I),
    "IP address": re.compile(r"(?<![\d.])(?!127\.|0\.0\.0\.0)(?:\d{1,3}\.){3}\d{1,3}(?![\d.])"),
    "MAC address": re.compile(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b", re.I),
    "SSH login": re.compile(r"\bssh\s+\S+", re.I),
}
root = pathlib.Path(__file__).resolve().parent
hits = 0
for f in sorted(p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts):
    if f.name == "scan.py":
        continue
    try:
        lines = f.read_text().splitlines()
    except UnicodeDecodeError:
        continue
    for n, line in enumerate(lines, 1):
        where = f"{f.relative_to(root)}:{n}"
        if SECRET.search(line):
            hits += 1
            print(f"[POSSIBLE SECRET] {where}  (hidden)")
            continue
        for kind, pattern in CHECKS.items():
            if pattern.search(line):
                hits += 1
                print(f"[{kind}] {where}\n    {line.strip()[:140]}")
print(f"\n{hits} thing(s) to look at" if hits else "\nClean: nothing private found")
sys.exit(bool(hits))
