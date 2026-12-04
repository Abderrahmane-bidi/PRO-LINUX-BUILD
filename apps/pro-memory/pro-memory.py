#!/usr/bin/env python3
"""PRO MEMORY - live RAM and swap monitor using Linux procfs."""
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

def read_memory():
    values = {}
    with open("/proc/meminfo", encoding="ascii") as stream:
        for line in stream:
            key, value = line.split(":", 1)
            values[key] = int(value.strip().split()[0]) * 1024
    total = values.get("MemTotal", 0)
    available = values.get("MemAvailable", values.get("MemFree", 0))
    used = max(total - available, 0)
    swap_total = values.get("SwapTotal", 0)
    swap_free = values.get("SwapFree", 0)
    return total, used, available, swap_total, max(swap_total - swap_free, 0)

def human(size):
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}"
        value /= 1024

class MemoryMonitor(Gtk.Window):
    def __init__(self):
        super().__init__(title="PRO MEMORY")
        self.set_default_size(620, 430)
        self.set_border_width(22)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.add(box)
        title = Gtk.Label()
        title.set_markup('<span foreground="#65c8ed" size="xx-large" weight="bold">PRO MEMORY</span>')
        title.set_xalign(0)
        box.pack_start(title, False, False, 0)
        intro = Gtk.Label(label="Live memory usage from the Linux kernel.")
        intro.set_xalign(0)
        box.pack_start(intro, False, False, 0)
        self.ram_title = Gtk.Label()
        self.ram_title.set_xalign(0)
        box.pack_start(self.ram_title, False, False, 0)
        self.ram_bar = Gtk.ProgressBar()
        box.pack_start(self.ram_bar, False, False, 0)
        self.swap_title = Gtk.Label()
        self.swap_title.set_xalign(0)
        box.pack_start(self.swap_title, False, False, 0)
        self.swap_bar = Gtk.ProgressBar()
        box.pack_start(self.swap_bar, False, False, 0)
        self.available = Gtk.Label()
        self.available.set_xalign(0)
        box.pack_start(self.available, False, False, 0)
        refresh = Gtk.Button(label="Refresh now")
        refresh.connect("clicked", lambda *_: self.update())
        box.pack_start(refresh, False, False, 8)
        note = Gtk.Label(label="PRO MEMORY monitors usage; it does not force-close apps or alter system memory.")
        note.set_line_wrap(True)
        note.get_style_context().add_class("dim-label")
        box.pack_end(note, False, False, 0)
        self.update()
        GLib.timeout_add_seconds(2, self.update)

    def update(self):
        total, used, available, swap_total, swap_used = read_memory()
        ram_fraction = used / total if total else 0
        swap_fraction = swap_used / swap_total if swap_total else 0
        self.ram_title.set_text(f"RAM: {human(used)} used / {human(total)} total ({ram_fraction:.0%})")
        self.ram_bar.set_fraction(min(max(ram_fraction, 0), 1))
        self.swap_title.set_text(f"Swap: {human(swap_used)} used / {human(swap_total)} total")
        self.swap_bar.set_fraction(min(max(swap_fraction, 0), 1))
        self.available.set_text("Available RAM: " + human(available))
        return True

if __name__ == "__main__":
    window = MemoryMonitor()
    window.connect("destroy", Gtk.main_quit)
    window.show_all()
    Gtk.main()
