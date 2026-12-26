#!/usr/bin/env python3
# Small pop-ups for the top bar: popup.py volume | popup.py calendar
import os, re, subprocess, sys
import gi
gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GLib, Gtk

BAR_HEIGHT, GAP, SINK = 36, 8, "@DEFAULT_SINK@"

CSS = b"""
window { background: transparent; }
.panel { background: #18181B; border: 1px solid #3A3A40; border-radius: 14px;
         padding: 14px; color: #F7ECFF;
         font: bold 11pt "JetBrainsMono Nerd Font"; }
scale trough { background: #3A3A40; border: none; border-radius: 5px; min-height: 8px; }
scale highlight { background: #93A5FF; border: none; border-radius: 5px; }
scale slider { background: #FFFFFF; border: none; box-shadow: none; }
button { background: transparent; border: none; box-shadow: none; text-shadow: none;
         color: #93A5FF; padding: 4px 8px; }
button:hover { background: #3A3A40; }
calendar { background: transparent; border: none; color: #F7ECFF; padding: 4px; }
calendar.header, calendar.button { background: transparent; border: none; color: #FF7EB6; }
calendar.highlight { color: #FF7EB6; }
calendar:selected { background: #C2385F; color: #FFFFFF; border-radius: 6px; }
calendar:indeterminate { color: #55555D; }
"""

def pactl(*args):
    return subprocess.run(["pactl", *args], capture_output=True, text=True,
                          env={**os.environ, "LC_ALL": "C"}).stdout

def volume_panel():
    box = Gtk.Box(spacing=10)
    found = re.search(r"(\d+)%", pactl("get-sink-volume", SINK))
    mute = Gtk.Button()
    scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
    scale.set_size_request(220, -1)
    scale.set_draw_value(False)
    scale.set_value(int(found[1]) if found else 0)
    label = Gtk.Label(width_chars=4, xalign=1)

    def refresh():
        muted = "yes" in pactl("get-sink-mute", SINK)
        mute.set_label("\uf026" if muted else "\uf028")
        label.set_text("%d%%" % scale.get_value())

    def moved(_):
        pactl("set-sink-volume", SINK, "%d%%" % scale.get_value())
        label.set_text("%d%%" % scale.get_value())

    def toggled(_):
        pactl("set-sink-mute", SINK, "toggle")
        refresh()

    refresh()
    scale.connect("value-changed", moved)
    mute.connect("clicked", toggled)
    for w, grow in ((mute, False), (scale, True), (label, False)):
        box.pack_start(w, grow, grow, 0)
    return box

def calendar_panel():
    return Gtk.Calendar()

panel = {"volume": volume_panel, "calendar": calendar_panel}[sys.argv[1]]()

style = Gtk.CssProvider()
style.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(
    Gdk.Screen.get_default(), style, Gtk.STYLE_PROVIDER_PRIORITY_USER)

win = Gtk.Window(type=Gtk.WindowType.POPUP)
win.set_app_paintable(True)
visual = win.get_screen().get_rgba_visual()
if visual:
    win.set_visual(visual)
frame = Gtk.Box()
frame.get_style_context().add_class("panel")
frame.pack_start(panel, True, True, 0)
win.add(frame)
frame.show_all()

# Open just under the bar, centered on the mouse, without leaving the monitor
seat = Gdk.Display.get_default().get_default_seat()
_, x, y = seat.get_pointer().get_position()
area = Gdk.Display.get_default().get_monitor_at_point(x, y).get_geometry()
width = win.get_preferred_size()[1].width
left = min(max(x - width // 2, area.x + GAP), area.x + area.width - width - GAP)
win.move(left, area.y + BAR_HEIGHT + GAP)

def clicked(_, event):
    w, h = win.get_size()
    wx, wy = win.get_position()
    if not (wx <= event.x_root < wx + w and wy <= event.y_root < wy + h):
        Gtk.main_quit()

win.connect("button-press-event", clicked)
win.connect("key-press-event",
            lambda _, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else None)
win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.KEY_PRESS_MASK)
win.show()

# Capture input so that clicking anywhere else closes the pop-up
tries = 0
def grab():
    global tries
    tries += 1
    status = seat.grab(win.get_window(), Gdk.SeatCapabilities.ALL, True, None, None, None)
    if status == Gdk.GrabStatus.SUCCESS:
        return False
    if tries > 40:
        Gtk.main_quit()
    return True

GLib.timeout_add(25, grab)
Gtk.main()
