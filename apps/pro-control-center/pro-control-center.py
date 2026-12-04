#!/usr/bin/env python3
"""PRO CONTROL CENTER - a lightweight XFCE settings launcher."""
import subprocess
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

ITEMS = [
    ("🖥", "Display", "Screen resolution and monitors", ["xfce4-display-settings"]),
    ("🎨", "Appearance", "Themes, icons and fonts", ["xfce4-appearance-settings"]),
    ("⌨", "Keyboard", "Keyboard layout and shortcuts", ["xfce4-keyboard-settings"]),
    ("🖱", "Mouse and touchpad", "Pointer and touchpad settings", ["xfce4-mouse-settings"]),
    ("🔊", "Sound", "Audio devices and volume", ["pavucontrol"]),
    ("🌐", "Network", "Network connections", ["nm-connection-editor"]),
    ("🔋", "Power", "Power and screen behavior", ["xfce4-power-manager-settings"]),
    ("🪟", "Window manager", "Window behavior and shortcuts", ["xfwm4-settings"]),
]

class ControlCenter(Gtk.Window):
    def __init__(self):
        super().__init__(title="PRO CONTROL CENTER")
        self.set_default_size(760, 560)
        self.set_border_width(20)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.add(root)
        heading = Gtk.Label()
        heading.set_markup('<span foreground="#65c8ed" size="xx-large" weight="bold">PRO CONTROL CENTER</span>')
        heading.set_xalign(0)
        root.pack_start(heading, False, False, 0)
        intro = Gtk.Label(label="Manage your PRO LINUX desktop settings from one place.")
        intro.set_xalign(0)
        root.pack_start(intro, False, False, 0)
        grid = Gtk.Grid(column_spacing=12, row_spacing=12)
        root.pack_start(grid, True, True, 8)
        self.buttons = []
        for index, (icon, name, desc, command) in enumerate(ITEMS):
            card = Gtk.Frame()
            card.set_shadow_type(Gtk.ShadowType.IN)
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7)
            box.set_border_width(14)
            card.add(box)
            label = Gtk.Label()
            label.set_markup('<span size="xx-large">' + icon + '</span>')
            box.pack_start(label, False, False, 0)
            title = Gtk.Label()
            title.set_markup('<b>' + name + '</b>')
            box.pack_start(title, False, False, 0)
            detail = Gtk.Label(label=desc)
            detail.set_line_wrap(True)
            box.pack_start(detail, False, False, 0)
            button = Gtk.Button(label="Open")
            button.connect("clicked", self.open_setting, command)
            box.pack_start(button, False, False, 0)
            grid.attach(card, index % 2, index // 2, 1, 1)
            self.buttons.append(button)
        self.status = Gtk.Label(label="PRO LINUX • Power • Speed • Freedom")
        self.status.set_xalign(0)
        self.status.get_style_context().add_class("dim-label")
        root.pack_end(self.status, False, False, 0)

    def open_setting(self, _button, command):
        try:
            subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.status.set_text("Opened: " + command[0])
        except FileNotFoundError:
            self.status.set_text("This settings tool is not installed: " + command[0])

if __name__ == "__main__":
    window = ControlCenter()
    window.connect("destroy", Gtk.main_quit)
    window.show_all()
    Gtk.main()
