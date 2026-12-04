#!/usr/bin/env python3
"""Headless GTK smoke tests for PRO CONTROL CENTER, PRO TERMINAL and PRO MEMORY."""
import importlib.util
import os
os.environ.setdefault("LANG", "C.UTF-8")
os.environ.setdefault("LC_ALL", "C.UTF-8")
from gi.repository import Gtk
Gtk.init([])

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

control = load("pro_control_center", "apps/pro-control-center/pro-control-center.py")
terminal = load("pro_terminal", "apps/pro-terminal/pro-terminal.py")
memory = load("pro_memory", "apps/pro-memory/pro-memory.py")
welcome = load("pro_welcome", "apps/pro-welcome/pro-welcome.py")
settings = load("pro_settings", "apps/pro-settings/pro-settings.py")

windows = [control.ControlCenter(), terminal.ProTerminal(), memory.MemoryMonitor(), welcome.Welcome(first_run=False), settings.ProSettings()]
for window in windows:
    window.show_all()
while Gtk.events_pending():
    Gtk.main_iteration_do(False)

assert windows[0].get_title() == "PRO CONTROL CENTER"
assert len(windows[0].buttons) == len(control.ITEMS) == 8
assert windows[1].get_title() == "PRO TERMINAL"
assert windows[2].get_title() == "PRO MEMORY"
assert windows[3].get_title() == "PRO WELCOME"
assert windows[4].get_title() == "PRO SETTINGS"
assert len(windows[4].buttons) == len(settings.ITEMS) == 8
total, used, available, swap_total, swap_used = memory.read_memory()
assert total > 0 and 0 <= used <= total and 0 <= available <= total
assert windows[2].ram_bar.get_fraction() >= 0
print("PRO desktop tools smoke tests PASSED: Control Center, Terminal, Memory, Welcome and Settings.")
for window in windows:
    window.destroy()
