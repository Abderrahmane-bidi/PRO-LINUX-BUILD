#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
[[ -d "$ROOTFS_DIR" ]] || die "Run stage 02 first."
groups_to_add="sudo"
for group_name in audio video plugdev netdev; do
  if grep -q "^${group_name}:" "$ROOTFS_DIR/etc/group"; then
    groups_to_add="$groups_to_add,$group_name"
  fi
done
if ! chroot "$ROOTFS_DIR" id "$LIVE_USER" >/dev/null 2>&1; then
  chroot "$ROOTFS_DIR" useradd --create-home --shell /bin/bash --groups "$groups_to_add" "$LIVE_USER"
else
  chroot "$ROOTFS_DIR" usermod --append --groups "$groups_to_add" "$LIVE_USER"
fi
printf '%s:%s\n' "$LIVE_USER" "$LIVE_PASSWORD" | chroot "$ROOTFS_DIR" chpasswd
mkdir -p "$ROOTFS_DIR/etc/lightdm" "$ROOTFS_DIR/etc/sudoers.d"
cat > "$ROOTFS_DIR/etc/lightdm/lightdm.conf" <<'EOF'
[Seat:*]
greeter-session=lightdm-gtk-greeter
user-session=xfce
allow-guest=false
EOF
cat > "$ROOTFS_DIR/etc/sudoers.d/90-pro-linux-live" <<EOF
$LIVE_USER ALL=(ALL:ALL) NOPASSWD: ALL
EOF
chmod 0440 "$ROOTFS_DIR/etc/sudoers.d/90-pro-linux-live"
printf '%s\n' 'pro-linux' > "$ROOTFS_DIR/etc/hostname"
cat > "$ROOTFS_DIR/etc/hosts" <<'EOF'
127.0.0.1 localhost
127.0.1.1 pro-linux
::1 localhost ip6-localhost ip6-loopback
EOF
cat > "$ROOTFS_DIR/etc/pro-linux-release" <<EOF
NAME="$DISTRO_NAME"
VERSION="$DISTRO_VERSION"
BASE="Debian GNU/Linux 13 ($DISTRO_CODENAME)"
ARCHITECTURE="$ARCH"
FOUNDER_AND_CREATOR="Abderrahmane Bidi"
SLOGAN="Power • Speed • Freedom"
EOF
printf '%s\n' "PRO LINUX $DISTRO_VERSION" "Based on Debian GNU/Linux 13 $DISTRO_CODENAME" "Power • Speed • Freedom" > "$ROOTFS_DIR/etc/issue"
cat > "$ROOTFS_DIR/etc/motd" <<'EOF'
PRO LINUX — Power • Speed • Freedom
Welcome to your PRO LINUX live session.
EOF
# Configure Calamares as the PRO LINUX graphical installer.
if [[ -f "$ROOTFS_DIR/etc/calamares/settings.conf" ]]; then
  sed -i 's/^branding: debian$/branding: default/' "$ROOTFS_DIR/etc/calamares/settings.conf"
  # Keep the tested Debian Calamares module sequence, but require a final confirmation
  # before any disk-writing installation jobs are executed.
  if grep -q '^prompt-install:' "$ROOTFS_DIR/etc/calamares/settings.conf"; then
    sed -i 's/^prompt-install:.*/prompt-install: true/' "$ROOTFS_DIR/etc/calamares/settings.conf"
  else
    printf '\nprompt-install: true\n' >> "$ROOTFS_DIR/etc/calamares/settings.conf"
  fi
  if [[ -f "$ROOTFS_DIR/etc/calamares/modules/partition.conf" ]]; then
    if grep -q '^initialPartitioningChoice:' "$ROOTFS_DIR/etc/calamares/modules/partition.conf"; then
      sed -i 's/^initialPartitioningChoice:.*/initialPartitioningChoice: none/' "$ROOTFS_DIR/etc/calamares/modules/partition.conf"
    else
      printf '\ninitialPartitioningChoice: none\n' >> "$ROOTFS_DIR/etc/calamares/modules/partition.conf"
    fi
  else
    mkdir -p "$ROOTFS_DIR/etc/calamares/modules"
    printf 'initialPartitioningChoice: none\n' > "$ROOTFS_DIR/etc/calamares/modules/partition.conf"
  fi
  rm -f "$ROOTFS_DIR/etc/xdg/autostart/calamares-desktop-icon.desktop"
  rm -f "$ROOTFS_DIR/usr/share/applications/calamares-install-debian.desktop"
  mkdir -p "$ROOTFS_DIR/usr/share/applications" "$ROOTFS_DIR/home/$LIVE_USER/Desktop"
  cat > "$ROOTFS_DIR/usr/share/applications/pro-linux-installer.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Install PRO LINUX
Name[ar]=تثبيت PRO LINUX
Name[fr]=Installer PRO LINUX
Comment=Install PRO LINUX on your computer
Comment[ar]=تثبيت نظام PRO LINUX على الحاسوب
Exec=pkexec calamares
Icon=system-software-install
Terminal=false
Categories=System;
StartupNotify=true
DESKTOP
  cp "$ROOTFS_DIR/usr/share/applications/pro-linux-installer.desktop" "$ROOTFS_DIR/home/$LIVE_USER/Desktop/"
  chroot "$ROOTFS_DIR" chown -R "$LIVE_USER:$LIVE_USER" "/home/$LIVE_USER/Desktop"
  chmod 0755 "$ROOTFS_DIR/usr/share/applications/pro-linux-installer.desktop" "$ROOTFS_DIR/home/$LIVE_USER/Desktop/pro-linux-installer.desktop"
fi
# Install PRO Monitor, the lightweight GTK3 system monitor.
mkdir -p "$ROOTFS_DIR/opt/pro-monitor" "$ROOTFS_DIR/usr/share/applications"
install -m 0755 "$ROOT_DIR/apps/pro-monitor/pro-monitor.py" "$ROOTFS_DIR/opt/pro-monitor/pro-monitor.py"
cat > "$ROOTFS_DIR/usr/share/applications/pro-monitor.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=PRO Monitor
Name[ar]=مراقب PRO
Name[fr]=Moniteur PRO
Comment=Monitor CPU, memory, storage and network activity
Comment[ar]=مراقبة المعالج والذاكرة والتخزين والشبكة
Exec=python3 /opt/pro-monitor/pro-monitor.py
Icon=utilities-system-monitor
Terminal=false
Categories=System;Monitor;
StartupNotify=true
DESKTOP
chmod 0644 "$ROOTFS_DIR/usr/share/applications/pro-monitor.desktop"
# Install the experimental, read-only GTK3 PRO STORE catalog.
mkdir -p "$ROOTFS_DIR/opt/pro-store" "$ROOTFS_DIR/usr/share/applications"
install -m 0755 "$ROOT_DIR/apps/pro-store/pro-store.py" "$ROOTFS_DIR/opt/pro-store/pro-store.py"
for tool_file in ppm.py pro_verify.py pro_repo_verify.py pro_store_catalog.py; do
  install -m 0644 "$ROOT_DIR/tools/$tool_file" "$ROOTFS_DIR/opt/pro-store/$tool_file"
done
cat > "$ROOTFS_DIR/usr/share/applications/pro-store.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=PRO STORE
Name[ar]=متجر PRO
Name[fr]=Boutique PRO
Comment=Browse and verify local PRO packages (read only)
Comment[ar]=تصفح حزم PRO المحلية والتحقق منها — للقراءة فقط
Exec=python3 /opt/pro-store/pro-store.py
Icon=system-software-install
Terminal=false
Categories=System;
StartupNotify=true
DESKTOP
chmod 0644 "$ROOTFS_DIR/usr/share/applications/pro-store.desktop"
log "[04/08] PRO LINUX identity, live user and XFCE login configured."
log "Live account: $LIVE_USER (password configured in config/build.conf)"
