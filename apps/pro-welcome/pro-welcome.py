#!/usr/bin/env python3
"""PRO WELCOME - first-run guide and launchpad for PRO LINUX."""
import locale
import os
import shutil
import subprocess
import sys
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

try:
    locale.setlocale(locale.LC_ALL, "")
except locale.Error:
    pass
LANG = (locale.getlocale()[0] or "").lower()
AR = LANG.startswith("ar")
FR = LANG.startswith("fr")

TEXT = {
    "ar": {
        "title":"مرحباً بك في PRO LINUX", "subtitle":"Power • Speed • Freedom",
        "intro":"كل ما تحتاجه للبدء، في مكان واحد.",
        "store":"افتح متجر PRO", "control":"إعدادات النظام", "settings":"تخصيص PRO LINUX",
        "terminal":"افتح الطرفية", "website":"الموقع الرسمي", "finish":"لنبدأ",
        "note":"يمكنك فتح PRO Welcome لاحقاً من قائمة التطبيقات.",
        "missing":"هذا التطبيق غير متاح في هذه النسخة."
    },
    "fr": {
        "title":"Bienvenue dans PRO LINUX", "subtitle":"Power • Speed • Freedom",
        "intro":"Tout ce qu’il vous faut pour commencer, au même endroit.",
        "store":"Ouvrir PRO STORE", "control":"Paramètres système", "settings":"Personnaliser PRO LINUX",
        "terminal":"Ouvrir le terminal", "website":"Site officiel", "finish":"Commencer",
        "note":"Vous pouvez rouvrir PRO Welcome depuis le menu des applications.",
        "missing":"Cette application n’est pas disponible dans cette édition."
    },
    "en": {
        "title":"Welcome to PRO LINUX", "subtitle":"Power • Speed • Freedom",
        "intro":"Everything you need to get started, in one place.",
        "store":"Open PRO STORE", "control":"System settings", "settings":"Customize PRO LINUX",
        "terminal":"Open Terminal", "website":"Official website", "finish":"Get started",
        "note":"You can open PRO Welcome again from the applications menu.",
        "missing":"This application is not available in this edition."
    }
}
T = TEXT["ar" if AR else "fr" if FR else "en"]
RTL = Gtk.TextDirection.RTL if AR else Gtk.TextDirection.LTR
MARKER = os.path.expanduser("~/.config/pro-linux/welcome-seen")

class Welcome(Gtk.Window):
    def __init__(self, first_run=False):
        super().__init__(title="PRO WELCOME")
        self.first_run = first_run
        self.set_default_size(680, 520)
        self.set_border_width(26)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_direction(RTL)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        self.add(root)
        heading = Gtk.Label()
        heading.set_markup('<span foreground="#79cde5" size="xx-large" weight="bold">PRO LINUX</span>')
        root.pack_start(heading, False, False, 8)
        title = Gtk.Label(label=T["title"])
        title.set_markup("<span size='x-large' weight='bold'>" + GLib_escape(T["title"]) + "</span>")
        root.pack_start(title, False, False, 0)
        slogan = Gtk.Label(label=T["subtitle"])
        slogan.get_style_context().add_class("dim-label")
        root.pack_start(slogan, False, False, 0)
        intro = Gtk.Label(label=T["intro"])
        root.pack_start(intro, False, False, 0)
        grid = Gtk.Grid(column_spacing=12, row_spacing=12)
        root.pack_start(grid, True, True, 10)
        actions = [
            ("🛍", T["store"], "pro-store"),
            ("⚙", T["control"], "pro-control-center"),
            ("🎨", T["settings"], "pro-settings"),
            ("⌨", T["terminal"], "pro-terminal"),
        ]
        for i, (icon, label, command) in enumerate(actions):
            button = Gtk.Button(label=icon + "  " + label)
            button.set_size_request(230, 64)
            button.connect("clicked", self.launch, command)
            grid.attach(button, i % 2, i // 2, 1, 1)
        website = Gtk.Button(label="🌐  " + T["website"])
        website.connect("clicked", self.launch_url)
        root.pack_start(website, False, False, 0)
        note = Gtk.Label(label=T["note"])
        note.set_line_wrap(True)
        note.get_style_context().add_class("dim-label")
        root.pack_start(note, False, False, 0)
        finish = Gtk.Button(label=T["finish"])
        finish.get_style_context().add_class("suggested-action")
        finish.connect("clicked", self.finish)
        root.pack_start(finish, False, False, 0)
        self.connect("delete-event", self.on_close)

    def launch(self, _button, command):
        executable = shutil.which(command)
        if not executable:
            dialog = Gtk.MessageDialog(transient_for=self, flags=0,
                message_type=Gtk.MessageType.INFO, buttons=Gtk.ButtonsType.OK,
                text=T["missing"])
            dialog.run()
            dialog.destroy()
            return
        subprocess.Popen([executable], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def launch_url(self, _button):
        subprocess.Popen(["xdg-open", "https://abderrahmane-bidi.github.io/pro-linux/"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def finish(self, _button):
        if self.first_run:
            os.makedirs(os.path.dirname(MARKER), exist_ok=True)
            with open(MARKER, "w", encoding="utf-8") as stream:
                stream.write("seen\n")
        self.destroy()

    def on_close(self, *_args):
        if self.first_run:
            os.makedirs(os.path.dirname(MARKER), exist_ok=True)
            with open(MARKER, "w", encoding="utf-8") as stream:
                stream.write("seen\n")
        return False

def GLib_escape(value):
    from gi.repository import GLib
    return GLib.markup_escape_text(value)

if __name__ == "__main__":
    first = "--first-run" in sys.argv
    if first and os.path.exists(MARKER):
        sys.exit(0)
    window = Welcome(first_run=first)
    window.connect("destroy", Gtk.main_quit)
    window.show_all()
    Gtk.main()
