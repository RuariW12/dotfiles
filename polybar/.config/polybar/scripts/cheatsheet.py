#!/usr/bin/env python3
# Cheat sheet for the top bar. Every .txt file in ~/.config/cheatsheet is a tab.
import os, pathlib, re, signal, sys
import gi
gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GLib, Gtk

WIDTH, HEIGHT, BAR_HEIGHT, GAP = 430, 760, 36, 8
FOLDER = pathlib.Path.home() / ".config/cheatsheet"
RUN = pathlib.Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp"))
PID, LAST = RUN / "cheatsheet.pid", RUN / "cheatsheet.tab"

# Clicking the icon again closes the open one
try:
    old = int(PID.read_text())
    if b"cheatsheet.py" in pathlib.Path(f"/proc/{old}/cmdline").read_bytes():
        os.kill(old, signal.SIGTERM)
        sys.exit()
except (OSError, ValueError):
    pass
PID.write_text(str(os.getpid()))

CSS = b"""
window { background: transparent; }
.panel { background: rgba(24, 24, 27, 0.95); border: 1px solid #3A3A40;
         border-radius: 16px; padding: 14px; color: #F5F5F7;
         font: 10.5pt "JetBrainsMono Nerd Font"; }
scrolledwindow, viewport, stack { background: transparent; border: none; }
button { background: transparent; border: none; box-shadow: none; text-shadow: none;
         color: #A6A6AF; border-radius: 10px; padding: 6px 14px; font-weight: bold; }
button:hover { background: #2B2B30; }
button:checked { background: #C2385F; color: #FFFFFF; }
.section { color: #E0527A; font-weight: bold; }
.key { background: #2E2E33; border-radius: 6px; padding: 3px 8px; font-weight: bold; }
.what { color: #D0D0D8; }
scrollbar { background: transparent; border: none; }
scrollbar slider { background: #4A4A52; border: none; min-width: 5px; border-radius: 5px; }
"""

def styled(label, name, **props):
    w = Gtk.Label(label=label, xalign=0, **props)
    w.get_style_context().add_class(name)
    return w

def page(lines):
    grid = Gtk.Grid(column_spacing=12, row_spacing=7, margin_end=12, margin_bottom=8)
    row = 0
    for line in lines:
        line = line.rstrip()
        if line.startswith("## "):
            grid.attach(styled(line[3:], "section", margin_top=14 if row else 6,
                               margin_bottom=2), 0, row, 2, 1)
        elif line:
            # Keys and description are separated by two or more spaces
            parts = re.split(r"\s{2,}", line, maxsplit=1)
            grid.attach(styled(parts[0], "key", halign=Gtk.Align.START,
                               valign=Gtk.Align.START), 0, row, 1, 1)
            if len(parts) > 1:
                grid.attach(styled(parts[1], "what", wrap=True, hexpand=True,
                                   margin_top=3), 1, row, 1, 1)
        row += 1
    scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True)
    scroll.add(grid)
    return scroll

style = Gtk.CssProvider()
style.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(
    Gdk.Screen.get_default(), style, Gtk.STYLE_PROVIDER_PRIORITY_USER)

stack = Gtk.Stack(vexpand=True)
tabs = Gtk.Box(spacing=4)
buttons, group = {}, None

def pick(button, name):
    if button.get_active():
        stack.set_visible_child_name(name)
        LAST.write_text(name)

for f in sorted(FOLDER.glob("*.txt")):
    lines = f.read_text().splitlines()
    title = f.stem
    if lines and lines[0].startswith("# "):
        title = lines.pop(0)[2:]
    stack.add_named(page(lines), f.name)
    b = Gtk.RadioButton.new_with_label_from_widget(group, title)
    b.set_mode(False)
    b.connect("toggled", pick, f.name)
    group = group or b
    buttons[f.name] = b
    tabs.pack_start(b, False, False, 0)

tab_row = Gtk.ScrolledWindow(vscrollbar_policy=Gtk.PolicyType.NEVER,
                             hscrollbar_policy=Gtk.PolicyType.EXTERNAL)
tab_row.add(tabs)

box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
box.get_style_context().add_class("panel")
box.pack_start(tab_row, False, False, 0)
box.pack_start(stack, True, True, 0)

win = Gtk.Window(type=Gtk.WindowType.POPUP)
win.set_app_paintable(True)
visual = win.get_screen().get_rgba_visual()
if visual:
    win.set_visual(visual)
win.add(box)
box.show_all()

last = LAST.read_text() if LAST.exists() else ""
if last in buttons:
    buttons[last].set_active(True)
    stack.set_visible_child_name(last)

# Let the mouse wheel over the tabs scroll sideways when there are many
def wheel(_, event):
    _, dx, dy = event.get_scroll_deltas()
    step = {Gdk.ScrollDirection.UP: -60, Gdk.ScrollDirection.DOWN: 60}.get(
        event.direction, (dx + dy) * 60)
    adj = tab_row.get_hadjustment()
    adj.set_value(adj.get_value() + step)
    return True
tab_row.connect("scroll-event", wheel)

display = Gdk.Display.get_default()
_, x, y = display.get_default_seat().get_pointer().get_position()
area = display.get_monitor_at_point(x, y).get_geometry()
height = min(HEIGHT, area.height - BAR_HEIGHT - 2 * GAP)
win.set_size_request(WIDTH, height)
win.resize(WIDTH, height)
win.move(min(max(x - WIDTH // 2, area.x + GAP), area.x + area.width - WIDTH - GAP),
         area.y + BAR_HEIGHT + GAP)

GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, Gtk.main_quit)
win.show()

# Close when you click anywhere else. Only the mouse is captured, so you can
# keep typing in another window while the panel is open.
def clicked(_, event):
    w, h = win.get_size()
    wx, wy = win.get_position()
    inside = wx <= event.x_root < wx + w and wy <= event.y_root < wy + h
    if event.button <= 3 and not inside:
        Gtk.main_quit()

win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
win.connect("button-press-event", clicked)

tries = 0
def grab():
    global tries
    tries += 1
    status = display.get_default_seat().grab(
        win.get_window(), Gdk.SeatCapabilities.ALL_POINTING, True, None, None, None)
    return status != Gdk.GrabStatus.SUCCESS and tries < 40

GLib.timeout_add(25, grab)
Gtk.main()
PID.unlink(missing_ok=True)
