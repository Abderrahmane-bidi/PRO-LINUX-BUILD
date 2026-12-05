#!/usr/bin/env python3
"""PRO Monitor — lightweight GTK3 system monitor for PRO LINUX."""
import platform
import socket
import time

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk

try:
    import psutil
except ImportError as exc:
    raise SystemExit("PRO Monitor requires python3-psutil.") from exc


APP_NAME = "PRO Monitor"
CSS = """
window { background: #0b1220; color: #e8f0ff; }
.header { background: #101d33; padding: 18px; }
.title { color: #f3f7ff; font-size: 21px; font-weight: bold; }
.subtitle { color: #8fa9cc; font-size: 11px; }
.panel { background: #13233b; border: 1px solid #203b5d; border-radius: 12px; padding: 16px; }
.panel-title { color: #77b7ff; font-size: 13px; font-weight: bold; }
.metric { color: #f3f7ff; font-size: 25px; font-weight: bold; }
.detail { color: #9db2ce; font-size: 11px; }
progressbar trough { background: #233650; border-radius: 6px; min-height: 9px; }
progressbar progress { background: #2588ee; border-radius: 6px; }
button { background: #1b3658; color: #e8f0ff; border: 1px solid #31577f; border-radius: 7px; padding: 7px 12px; }
button:hover { background: #254a76; }
"""


def fmt_bytes(value):
    units = ("B", "KB", "MB", "GB", "TB")
    amount = float(value)
    for unit in units:
        if amount < 1024 or unit == units[-1]:
            return f"{amount:.1f} {unit}"
        amount /= 1024
    return f"{amount:.1f} TB"


class MetricPanel(Gtk.Box):
    def __init__(self, title, icon):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=9)
        self.get_style_context().add_class("panel")
        heading = Gtk.Box(spacing=8)
        heading.pack_start(Gtk.Label(label=icon), False, False, 0)
        label = Gtk.Label(label=title, xalign=0)
        label.get_style_context().add_class("panel-title")
        heading.pack_start(label, True, True, 0)
        self.pack_start(heading, False, False, 0)
        self.value = Gtk.Label(label="—", xalign=0)
        self.value.get_style_context().add_class("metric")
        self.pack_start(self.value, False, False, 0)
        self.bar = Gtk.ProgressBar()
        self.bar.set_show_text(False)
        self.pack_start(self.bar, False, False, 0)
        self.detail = Gtk.Label(label="", xalign=0)
        self.detail.get_style_context().add_class("detail")
        self.pack_start(self.detail, False, False, 0)

    def set_metric(self, value, fraction, detail):
        self.value.set_text(value)
        self.bar.set_fraction(max(0.0, min(1.0, fraction)))
        self.detail.set_text(detail)


class ProMonitor(Gtk.Window):
    def __init__(self):
        super().__init__(title=APP_NAME)
        self.set_default_size(760, 520)
        self.set_border_width(0)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.last_net = psutil.net_io_counters()
        self.last_net_time = time.monotonic()
        self.cpu = psutil.cpu_percent(interval=None)
        self._apply_css()

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root)

        header = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        header.get_style_context().add_class("header")
        title = Gtk.Label(label="PRO Monitor", xalign=0)
        title.get_style_context().add_class("title")
        host = socket.gethostname()
        kernel = platform.release()
        subtitle = Gtk.Label(label=f"System performance at a glance  •  {host}  •  Linux {kernel}", xalign=0)
        subtitle.get_style_context().add_class("subtitle")
        header.pack_start(title, False, False, 0)
        header.pack_start(subtitle, False, False, 0)
        root.pack_start(header, False, False, 0)

        grid = Gtk.Grid(column_spacing=14, row_spacing=14)
        grid.set_border_width(18)
        grid.set_column_homogeneous(True)
        grid.set_row_homogeneous(True)
        root.pack_start(grid, True, True, 0)

        self.cpu_panel = MetricPanel("PROCESSOR", "▰")
        self.ram_panel = MetricPanel("MEMORY", "▦")
        self.disk_panel = MetricPanel("STORAGE", "▤")
        self.net_panel = MetricPanel("NETWORK", "⇅")
        grid.attach(self.cpu_panel, 0, 0, 1, 1)
        grid.attach(self.ram_panel, 1, 0, 1, 1)
        grid.attach(self.disk_panel, 0, 1, 1, 1)
        grid.attach(self.net_panel, 1, 1, 1, 1)

        footer = Gtk.Box(spacing=8)
        footer.set_border_width(12)
        self.status = Gtk.Label(label="Updating every second", xalign=0)
        self.status.get_style_context().add_class("subtitle")
        footer.pack_start(self.status, True, True, 0)
        refresh = Gtk.Button(label="Refresh now")
        refresh.connect("clicked", lambda *_: self.update_metrics())
        footer.pack_end(refresh, False, False, 0)
        root.pack_end(footer, False, False, 0)

        self.connect("destroy", Gtk.main_quit)
        self.update_metrics()
        GLib.timeout_add_seconds(1, self.update_metrics)

    def _apply_css(self):
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def update_metrics(self):
        try:
            cpu = psutil.cpu_percent(interval=None)
            cores = psutil.cpu_count(logical=True) or 1
            freq = psutil.cpu_freq()
            freq_text = f"{freq.current / 1000:.2f} GHz" if freq else "Frequency unavailable"
            self.cpu_panel.set_metric(
                f"{cpu:.0f}%", cpu / 100,
                f"{cores} logical cores  •  {freq_text}"
            )

            mem = psutil.virtual_memory()
            self.ram_panel.set_metric(
                f"{mem.percent:.0f}%", mem.percent / 100,
                f"{fmt_bytes(mem.used)} used  •  {fmt_bytes(mem.total)} total"
            )

            usage = psutil.disk_usage("/")
            self.disk_panel.set_metric(
                f"{usage.percent:.0f}%", usage.percent / 100,
                f"{fmt_bytes(usage.used)} used  •  {fmt_bytes(usage.total)} total"
            )

            now = time.monotonic()
            net = psutil.net_io_counters()
            elapsed = max(now - self.last_net_time, 0.001)
            down = max(0, net.bytes_recv - self.last_net.bytes_recv) / elapsed
            up = max(0, net.bytes_sent - self.last_net.bytes_sent) / elapsed
            self.last_net, self.last_net_time = net, now
            peak = max(down, up, 1)
            self.net_panel.set_metric(
                f"↓ {fmt_bytes(down)}/s", min(peak / (10 * 1024 * 1024), 1),
                f"↑ {fmt_bytes(up)}/s  •  totals: ↓ {fmt_bytes(net.bytes_recv)} / ↑ {fmt_bytes(net.bytes_sent)}"
            )
            uptime_seconds = max(0, int(time.time() - psutil.boot_time()))
            days, remainder = divmod(uptime_seconds, 86400)
            hours, remainder = divmod(remainder, 3600)
            minutes, _ = divmod(remainder, 60)
            uptime = f"{days}d {hours}h {minutes}m" if days else f"{hours}h {minutes}m"
            self.status.set_text(f"Uptime: {uptime}  •  Live data refreshed just now")
        except (OSError, PermissionError) as exc:
            self.status.set_text(f"Unable to read some system metrics: {exc}")
        return True


if __name__ == "__main__":
    app = ProMonitor()
    app.show_all()
    Gtk.main()
