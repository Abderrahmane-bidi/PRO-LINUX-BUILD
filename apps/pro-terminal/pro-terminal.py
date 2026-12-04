#!/usr/bin/env python3
"""PRO TERMINAL - branded launcher for the XFCE terminal."""
import shutil
import subprocess
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

class ProTerminal(Gtk.Window):
    def __init__(self):
        super().__init__(title="PRO TERMINAL")
        self.set_default_size(560, 360)
        self.set_border_width(22)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.add(box)
        title = Gtk.Label()
        title.set_markup('<span foreground="#65c8ed" size="xx-large" weight="bold">PRO TERMINAL</span>')
        title.set_xalign(0)
        box.pack_start(title, False, False, 0)
        desc = Gtk.Label(label="A quick, branded entry point to the powerful XFCE terminal.")
        desc.set_xalign(0)
        desc.set_line_wrap(True)
        box.pack_start(desc, False, False, 0)
        self.status = Gtk.Label(label="Your commands run in XFCE Terminal.")
        self.status.set_xalign(0)
        box.pack_start(self.status, False, False, 0)
        launch = Gtk.Button(label="Open Terminal")
        launch.get_style_context().add_class("suggested-action")
        launch.connect("clicked", self.launch_terminal)
        box.pack_start(launch, False, False, 0)
        quick = Gtk.Grid(column_spacing=10, row_spacing=10)
        box.pack_start(quick, False, False, 8)
        for i, (label, args) in enumerate([
            ("System monitor", ["htop"]),
            ("Current folder", ["bash", "-lc", "pwd; exec bash"]),
            ("Terminal help", ["bash", "-lc", "echo 'PRO LINUX terminal'; echo 'Type commands here.'; exec bash"]),
        ]):
            button = Gtk.Button(label=label)
            button.connect("clicked", self.launch_with, args)
            quick.attach(button, i % 2, i // 2, 1, 1)
        footer = Gtk.Label(label="PRO LINUX • Power • Speed • Freedom")
        footer.get_style_context().add_class("dim-label")
        box.pack_end(footer, False, False, 0)

    def launch_terminal(self, _button):
        self.launch_with(_button, [])

    def launch_with(self, _button, args):
        terminal = shutil.which("xfce4-terminal")
        if not terminal:
            self.status.set_text("xfce4-terminal is not installed.")
            return
        command = [terminal]
        if args:
            command += ["--command", " ".join(subprocess.list2cmdline([part]) for part in args)]
        try:
            subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.status.set_text("Terminal launched.")
        except OSError as exc:
            self.status.set_text("Could not launch terminal: " + str(exc))

if __name__ == "__main__":
    window = ProTerminal()
    window.connect("destroy", Gtk.main_quit)
    window.show_all()
    Gtk.main()
