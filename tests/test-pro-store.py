#!/usr/bin/env python3
"""Headless GTK smoke test for PRO STORE."""
import importlib.util
import os
import sys

os.environ.setdefault("LANG", "C.UTF-8")
os.environ.setdefault("LC_ALL", "C.UTF-8")

from gi.repository import Gtk

Gtk.init([])

spec = importlib.util.spec_from_file_location(
    "pro_store", "apps/pro-store/pro-store.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

window = module.ProStore()
window.show_all()

# Process pending GTK events so layout and widgets are actually realized.
while Gtk.events_pending():
    Gtk.main_iteration_do(False)

assert window.get_title() == "PRO STORE", window.get_title()
rows = window.listbox.get_children()
assert len(rows) == len(module.APPS), (
    f"Expected {len(module.APPS)} app rows, got {len(rows)}"
)
assert window.search is not None, "Search widget was not created"
assert window.category is not None, "Category selector was not created"
assert window.get_visible(), "Main window did not become visible"

print(
    f"PRO STORE GTK smoke test PASSED: window visible, "
    f"{len(rows)} app rows, search and category controls present."
)
window.destroy()
