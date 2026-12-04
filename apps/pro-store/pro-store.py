#!/usr/bin/env python3
"""PRO STORE - lightweight GTK application manager for PRO LINUX."""
import locale
import subprocess
import threading
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

try:
    locale.setlocale(locale.LC_ALL, "")
except locale.Error:
    pass
LANG = (locale.getlocale()[0] or "").lower()

TEXT = {
    "ar": {
        "title":"متجر PRO", "subtitle":"اكتشف تطبيقاتك وثبّتها بسهولة",
        "search":"ابحث عن تطبيق...", "all":"كل التطبيقات", "internet":"الإنترنت",
        "media":"الوسائط", "office":"الإنتاجية", "graphics":"الرسوم والتصميم",
        "system":"أدوات النظام", "install":"تثبيت", "remove":"إزالة",
        "installed":"مثبّت", "available":"متاح", "working":"جارٍ تنفيذ العملية...",
        "done":"اكتملت العملية.", "failed":"تعذّر إكمال العملية. تحقق من الاتصال والصلاحيات.",
        "confirm_install":"هل تريد تثبيت هذا التطبيق؟",
        "confirm_remove":"هل تريد إزالة هذا التطبيق؟",
        "cancel":"إلغاء", "yes":"متابعة", "empty":"لا توجد تطبيقات في هذا التصنيف.",
        "footer":"PRO LINUX • Power • Speed • Freedom",
        "need_auth":"قد تظهر نافذة تطلب كلمة مرور المسؤول."
    },
    "fr": {
        "title":"PRO STORE", "subtitle":"Découvrez et installez vos applications",
        "search":"Rechercher une application...", "all":"Toutes", "internet":"Internet",
        "media":"Multimédia", "office":"Productivité", "graphics":"Graphisme",
        "system":"Outils système", "install":"Installer", "remove":"Supprimer",
        "installed":"Installé", "available":"Disponible", "working":"Opération en cours...",
        "done":"Opération terminée.", "failed":"Échec. Vérifiez la connexion et les autorisations.",
        "confirm_install":"Voulez-vous installer cette application ?",
        "confirm_remove":"Voulez-vous supprimer cette application ?",
        "cancel":"Annuler", "yes":"Continuer", "empty":"Aucune application dans cette catégorie.",
        "footer":"PRO LINUX • Power • Speed • Freedom",
        "need_auth":"Une demande d’authentification peut apparaître."
    },
    "en": {
        "title":"PRO STORE", "subtitle":"Discover and install your apps",
        "search":"Search applications...", "all":"All apps", "internet":"Internet",
        "media":"Multimedia", "office":"Productivity", "graphics":"Graphics",
        "system":"System tools", "install":"Install", "remove":"Remove",
        "installed":"Installed", "available":"Available", "working":"Working...",
        "done":"Operation completed.", "failed":"Operation failed. Check connection and permissions.",
        "confirm_install":"Do you want to install this application?",
        "confirm_remove":"Do you want to remove this application?",
        "cancel":"Cancel", "yes":"Continue", "empty":"No apps in this category.",
        "footer":"PRO LINUX • Power • Speed • Freedom",
        "need_auth":"An administrator authentication prompt may appear."
    }
}
T = TEXT["ar" if LANG.startswith("ar") else "fr" if LANG.startswith("fr") else "en"]

APPS = [
    ("firefox-esr","Firefox ESR","متصفح الإنترنت","Internet browser","internet","🌐"),
    ("vlc","VLC Media Player","مشغل الفيديو والصوت","Video and audio player","media","▶"),
    ("libreoffice-writer","LibreOffice Writer","كتابة المستندات","Create documents","office","📝"),
    ("gimp","GIMP","تحرير الصور","Image editor","graphics","🎨"),
    ("audacity","Audacity","تحرير وتسجيل الصوت","Audio editor and recorder","media","🎧"),
    ("thunderbird","Thunderbird","البريد الإلكتروني","Email client","internet","✉"),
    ("transmission-gtk","Transmission","تنزيل ملفات التورنت","Torrent client","internet","⇩"),
    ("pavucontrol","PulseAudio Volume Control","التحكم في الصوت","Audio settings","system","🔊"),
    ("gnome-disk-utility","Disks","إدارة الأقراص","Manage disks","system","💽"),
    ("htop","htop","مراقبة موارد النظام","System resource monitor","system","▤"),
    ("ristretto","Ristretto","عارض الصور","Image viewer","graphics","🖼"),
    ("mousepad","Mousepad","محرر نصوص خفيف","Lightweight text editor","office","📝"),
    ("file-roller","Archive Manager","إدارة الملفات المضغوطة","Archive manager","system","🗜"),
    ("galculator","Galculator","آلة حاسبة علمية","Scientific calculator","system","🧮"),
    ("simple-scan","Document Scanner","مسح المستندات ضوئياً","Scan documents","system","📄"),
]

class ProStore(Gtk.Window):
    def __init__(self):
        super().__init__(title=T["title"])
        self.set_default_size(900, 650)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_border_width(18)
        self.set_direction(Gtk.TextDirection.RTL if LANG.startswith("ar") else Gtk.TextDirection.LTR)
        self.selected_category = "all"
        self.search_text = ""

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.add(outer)

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        titlebox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        title = Gtk.Label()
        title.set_markup('<span size="xx-large" weight="bold" foreground="#79cde5">PRO STORE</span>')
        title.set_xalign(0)
        subtitle = Gtk.Label(label=T["subtitle"])
        subtitle.set_xalign(0)
        subtitle.get_style_context().add_class("dim-label")
        titlebox.pack_start(title, False, False, 0)
        titlebox.pack_start(subtitle, False, False, 0)
        header.pack_start(titlebox, True, True, 0)
        outer.pack_start(header, False, False, 0)

        self.search = Gtk.SearchEntry()
        self.search.set_placeholder_text(T["search"])
        self.search.connect("search-changed", self.on_search)
        outer.pack_start(self.search, False, False, 0)

        self.category = Gtk.ComboBoxText()
        self.categories = [
            ("all",T["all"]),("internet",T["internet"]),("media",T["media"]),
            ("office",T["office"]),("graphics",T["graphics"]),("system",T["system"])
        ]
        for key, label in self.categories:
            self.category.append(key, label)
        self.category.set_active_id("all")
        self.category.connect("changed", self.on_category)
        outer.pack_start(self.category, False, False, 0)

        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        scroller.add(self.listbox)
        outer.pack_start(scroller, True, True, 0)

        self.status = Gtk.Label(label=T["need_auth"])
        self.status.set_xalign(0)
        self.status.set_line_wrap(True)
        outer.pack_start(self.status, False, False, 0)
        footer = Gtk.Label(label=T["footer"])
        footer.get_style_context().add_class("dim-label")
        outer.pack_start(footer, False, False, 0)
        self.refresh()

    def is_installed(self, package):
        result = subprocess.run(
            ["dpkg-query","-W","-f=${db:Status-Status}",package],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
        )
        return result.returncode == 0 and result.stdout.strip() == "installed"

    def on_search(self, entry):
        self.search_text = entry.get_text().strip().lower()
        self.refresh()

    def on_category(self, combo):
        self.selected_category = combo.get_active_id() or "all"
        self.refresh()

    def refresh(self):
        for child in self.listbox.get_children():
            self.listbox.remove(child)
        shown = 0
        for package, name, ar_desc, en_desc, category, icon in APPS:
            if self.selected_category != "all" and category != self.selected_category:
                continue
            haystack = (package + " " + name + " " + ar_desc + " " + en_desc).lower()
            if self.search_text and self.search_text not in haystack:
                continue
            installed = self.is_installed(package)
            row = Gtk.ListBoxRow()
            row.set_margin_bottom(8)
            frame = Gtk.Frame()
            frame.set_shadow_type(Gtk.ShadowType.IN)
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            box.set_border_width(12)
            frame.add(box)
            glyph = Gtk.Label(label=icon)
            glyph.set_size_request(48, 48)
            glyph.set_markup('<span size="xx-large">' + GLib.markup_escape_text(icon) + '</span>')
            box.pack_start(glyph, False, False, 0)
            info = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            appname = Gtk.Label()
            appname.set_markup("<b>" + GLib.markup_escape_text(name) + "</b>")
            appname.set_xalign(0)
            description = Gtk.Label(label=ar_desc if LANG.startswith("ar") else en_desc)
            description.set_xalign(0)
            description.get_style_context().add_class("dim-label")
            info.pack_start(appname, False, False, 0)
            info.pack_start(description, False, False, 0)
            box.pack_start(info, True, True, 0)
            button = Gtk.Button(label=T["remove"] if installed else T["install"])
            button.get_style_context().add_class("suggested-action" if not installed else "destructive-action")
            button.connect("clicked", self.on_action, package, name, installed)
            box.pack_end(button, False, False, 0)
            row.add(frame)
            self.listbox.add(row)
            shown += 1
        if shown == 0:
            empty = Gtk.Label(label=T["empty"])
            empty.set_margin_top(24)
            self.listbox.add(empty)
        self.listbox.show_all()

    def on_action(self, button, package, name, installed):
        message = T["confirm_remove"] if installed else T["confirm_install"]
        dialog = Gtk.MessageDialog(
            transient_for=self, flags=Gtk.DialogFlags.MODAL,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.NONE,
            text=name
        )
        dialog.format_secondary_text(message + "\n" + T["need_auth"])
        dialog.add_button(T["cancel"], Gtk.ResponseType.CANCEL)
        dialog.add_button(T["yes"], Gtk.ResponseType.OK)
        response = dialog.run()
        dialog.destroy()
        if response != Gtk.ResponseType.OK:
            return
        self.status.set_text(T["working"])
        for child in self.listbox.get_children():
            child.set_sensitive(False)
        threading.Thread(target=self.run_package_action, args=(package, installed), daemon=True).start()

    def run_package_action(self, package, installed):
        action = "remove" if installed else "install"
        command = ["pkexec","apt-get",action,"-y","--no-install-recommends",package]
        try:
            result = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            success = result.returncode == 0
        except Exception:
            success = False
        GLib.idle_add(self.finish_action, success)

    def finish_action(self, success):
        self.status.set_text(T["done"] if success else T["failed"])
        self.refresh()
        return False

if __name__ == "__main__":
    win = ProStore()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
