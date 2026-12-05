# PRO Monitor

A lightweight GTK3 system monitor designed for PRO LINUX (Debian Trixie + XFCE).

## Current features

- CPU utilization, logical core count, and current frequency when available.
- RAM utilization and used/total memory.
- Root filesystem utilization and used/total storage.
- Live network receive/send rates and cumulative traffic.
- Hostname, Linux kernel version, and system uptime.
- Dark blue PRO LINUX-inspired interface with one-second refresh and manual refresh.

## Runtime dependencies

- Python 3
- GTK 3 introspection bindings (`python3-gi`, `gir1.2-gtk-3.0`)
- `python3-psutil`

## Run from source

```bash
python3 pro-monitor.py
```

## Integration

The PRO LINUX build system installs this app into `/opt/pro-monitor` and adds a desktop launcher named **PRO Monitor**.

## Status

Initial development version. Hardware metrics depend on what the Linux kernel and psutil expose. This application reads system statistics; it does not change system settings. GUI behavior and hardware readings still need testing on a booted PRO LINUX system.
