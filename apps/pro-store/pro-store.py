#!/usr/bin/env python3
"""GTK3 read-only graphical front end for the experimental PRO STORE catalog."""
from __future__ import annotations

import sys
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
from pro_store_catalog import load_store_view


class ProStoreWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="PRO STORE")
        self.set_default_size(900, 600)
        self.set_border_width(18)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.repository = None
        self.packages = []

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.add(root)

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        title_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        title = Gtk.Label()
        title.set_markup('<span size="xx-large" weight="bold" foreground="#2389ff">PRO STORE</span>')
        title.set_xalign(0)
        subtitle = Gtk.Label(label="Experimental package catalog — read only")
        subtitle.set_xalign(0)
        subtitle.get_style_context().add_class("dim-label")
        title_box.pack_start(title, False, False, 0)
        title_box.pack_start(subtitle, False, False, 0)
        header.pack_start(title_box, True, True, 0)
        self.status = Gtk.Label(label="Choose a local repository to begin")
        header.pack_end(self.status, False, False, 0)
        root.pack_start(header, False, False, 0)

        controls = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.path_label = Gtk.Label(label="No repository selected")
        self.path_label.set_xalign(0)
        self.path_label.set_ellipsize(3)
        controls.pack_start(self.path_label, True, True, 0)
        browse = Gtk.Button(label="Open repository…")
        browse.connect("clicked", self.choose_repository)
        controls.pack_end(browse, False, False, 0)
        root.pack_start(controls, False, False, 0)

        filters = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.search = Gtk.SearchEntry()
        self.search.set_placeholder_text("Search packages…")
        self.search.connect("search-changed", self.refresh_rows)
        filters.pack_start(self.search, True, True, 0)
        self.arch = Gtk.ComboBoxText()
        for value, label in (("all", "All architectures"), ("amd64", "amd64"), ("arm64", "arm64")):
            self.arch.append(value, label)
        self.arch.set_active_id("all")
        self.arch.connect("changed", self.reload_repository)
        filters.pack_end(self.arch, False, False, 0)
        root.pack_start(filters, False, False, 0)

        self.store = Gtk.ListStore(str, str, str, str, str)
        self.view = Gtk.TreeView(model=self.store)
        for index, label in enumerate(("Package", "Version", "Architecture", "Size", "SHA-256")):
            renderer = Gtk.CellRendererText()
            column = Gtk.TreeViewColumn(label, renderer, text=index)
            column.set_resizable(True)
            column.set_expand(index in (0, 4))
            self.view.append_column(column)
        self.view.get_selection().connect("changed", self.show_package_details)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scroll.add(self.view)
        root.pack_start(scroll, True, True, 0)

        self.details = Gtk.Label(label="Select a package to inspect its metadata.")
        self.details.set_xalign(0)
        self.details.set_line_wrap(True)
        self.details.get_style_context().add_class("dim-label")
        root.pack_start(self.details, False, False, 0)

        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        footer.pack_start(Gtk.Label(label="Package installation is not available in this prototype."), True, True, 0)
        safe = Gtk.Label(label="READ ONLY")
        safe.get_style_context().add_class("suggested-action")
        footer.pack_end(safe, False, False, 0)
        root.pack_start(footer, False, False, 0)

        self.connect("destroy", Gtk.main_quit)
        self.show_all()

    def choose_repository(self, _button):
        dialog = Gtk.FileChooserDialog(
            title="Select PRO repository folder", parent=self,
            action=Gtk.FileChooserAction.SELECT_FOLDER
        )
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                           "Select", Gtk.ResponseType.ACCEPT)
        if dialog.run() == Gtk.ResponseType.ACCEPT:
            self.repository = Path(dialog.get_filename())
            self.path_label.set_text(str(self.repository))
            self.reload_repository()
        dialog.destroy()

    def reload_repository(self, *_args):
        if self.repository is None:
            return
        architecture = self.arch.get_active_id()
        try:
            result = load_store_view(
                self.repository,
                None if architecture == "all" else architecture
            )
        except (OSError, ValueError) as exc:
            self.store.clear()
            self.packages = []
            self.status.set_text("Repository validation failed")
            self.details.set_text(str(exc))
            return
        self.packages = result["packages"]
        self.status.set_text(
            f"Sequence {result['sequence']} · integrity verified · "
            f"signature: {result['signature_status']}"
        )
        self.refresh_rows()

    def refresh_rows(self, *_args):
        self.store.clear()
        query = self.search.get_text().strip().casefold()
        for item in self.packages:
            searchable = " ".join((item["name"], item["version"], item["architecture"])).casefold()
            if query and query not in searchable:
                continue
            size = f"{item['size']:,} bytes"
            self.store.append((item["name"], item["version"], item["architecture"],
                               size, item["sha256"]))

    def show_package_details(self, selection):
        model, treeiter = selection.get_selected()
        if treeiter is None:
            self.details.set_text("Select a package to inspect its metadata.")
            return
        name, version, architecture, size, digest = model[treeiter]
        self.details.set_text(
            f"{name} {version} · {architecture} · {size}\n"
            f"SHA-256: {digest}\n"
            "This catalog does not provide download or installation actions."
        )


def main():
    ProStoreWindow()
    Gtk.main()


if __name__ == "__main__":
    main()
