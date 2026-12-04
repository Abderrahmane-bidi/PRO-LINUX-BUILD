#!/usr/bin/env python3
"""PRO SETTINGS - a friendly hub for XFCE and PRO LINUX preferences."""
import shutil
import subprocess
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

ITEMS = [
    ("🖥", "Display", "Screen resolution and monitors", ["xfce4-display-settings"]),
    ("🎨", "Appearance", "GTK theme, icons and fonts", ["xfce4-appearance-settings"]),
    ("🖼", "Desktop", "Wallpaper and desktop icons", ["xfdesktop-settings"]),
    ("⌨", "Keyboard", "Layouts and shortcuts", ["xfce4-keyboard-settings"]),
    ("🖱", "Mouse", "Pointer and touchpad", ["xfce4-mouse-settings"]),
    ("🔊", "Sound", "Audio devices and volume", ["pavucontrol"]),
    ("🌐", "Network", "Network connections", ["nm-connection-editor"]),
    ("⚙", "All settings", "Open PRO CONTROL CENTER", ["pro-control-center"]),
]

class ProSettings(Gtk.Window):
    def __init__(self):
        super().__init__(title="PRO SETTINGS")
        self.set_default_size(760, 560)
        self.set_border_width(22)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.add(root)
        title = Gtk.Label()
        title.set_markup('<span foreground="#79cde5" size="xx-large" weight="bold">PRO SETTINGS</span>')
        title.set_xalign(0)
        root.pack_start(title, False, False, 0)
        desc = Gtk.Label(label="Personalize your PRO LINUX desktop.")
        desc.set_xalign(0)
        root.pack_start(desc, False, False, 0)
        grid = Gtk.Grid(column_spacing=12, row_spacing=12)
        root.pack_start(grid, True, True, 8)
        self.buttons = []
        for index, (icon, name, description, command) in enumerate(ITEMS):
            frame = Gtk.Frame()
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            box.set_border_width(14)
            frame.add(box)
            glyph = Gtk.Label(label=icon)
            glyph.set_markup('<span size="xx-large">' + icon + '</span>')
            box.pack_start(glyph, False, False, 0)
            label = Gtk.Label()
            label.set_markup("<b>" + name + "</b>")
            box.pack_start(label, False, False, 0)
            detail = Gtk.Label(label=description)
            detail.set_line_wrap(True)
            box.pack_start(detail, False, False, 0)
            button = Gtk.Button(label="Open")
            button.connect("clicked", self.open_tool, command)
            box.pack_start(button, False, False, 0)
            grid.attach(frame, index % 2, index // 2, 1, 1)
            self.buttons.append(button)
        self.status = Gtk.Label(label="PRO LINUX • Power • Speed • Freedom")
        self.status.set_xalign(0)
        root.pack_end(self.status, False, False, 0)

    def open_tool(self, _button, command):
        executable = shutil.which(command[0])
        if not executable:
            self.status.set_text("Not installed: " + command[0])
            return
        try:
            subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.status.set_text("Opened: " + command[0])
        except OSError as exc:
            self.status.set_text("Could not open tool: " + str(exc))

if __name__ == "__main__":
    window = ProSettings()
    window.connect("destroy", Gtk.main_quit)
    window.show_all()
    Gtk.main()
