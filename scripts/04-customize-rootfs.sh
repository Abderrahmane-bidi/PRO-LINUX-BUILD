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

# Build and install the first native PRO LINUX Debian package.
# The package is installed into the image root so dpkg tracks its files.
PACKAGE_DIR="$ROOT_DIR/packaging/pro-linux-release"
chmod 0755 "$PACKAGE_DIR/DEBIAN/postinst"
PACKAGE_FILE="$ROOT_DIR/output/pro-linux-release_1.0.0_all.deb"
mkdir -p "$ROOT_DIR/output"
dpkg-deb --root-owner-group --build "$PACKAGE_DIR" "$PACKAGE_FILE"
install -m 0644 "$PACKAGE_FILE" "$ROOTFS_DIR/tmp/pro-linux-release.deb"
chroot "$ROOTFS_DIR" dpkg -i /tmp/pro-linux-release.deb
rm -f "$ROOTFS_DIR/tmp/pro-linux-release.deb"
# Install the official PRO LINUX wallpaper and make it the XFCE default
# for the live account and every account created later by the installer.
WALLPAPER_PATH="/usr/share/backgrounds/pro-linux-wallpaper.svg"
mkdir -p "$ROOTFS_DIR/usr/share/backgrounds"
install -m 0644 "$ROOT_DIR/pro-linux-wallpaper.svg" "$ROOTFS_DIR$WALLPAPER_PATH"
XFCE_CONFIG_DIR="$ROOTFS_DIR/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml"
mkdir -p "$XFCE_CONFIG_DIR"
cat > "$XFCE_CONFIG_DIR/xfce4-desktop.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-desktop" version="1.0">
  <property name="backdrop" type="empty">
    <property name="screen0" type="empty">
      <property name="monitor0" type="empty">
        <property name="workspace0" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/pro-linux-wallpaper.svg"/>
          <property name="image-style" type="int" value="5"/>
          <property name="color-style" type="int" value="0"/>
        </property>
      </property>
    </property>
  </property>
</channel>
XML
LIVE_XFCE_CONFIG="$ROOTFS_DIR/home/$LIVE_USER/.config/xfce4/xfconf/xfce-perchannel-xml"
mkdir -p "$LIVE_XFCE_CONFIG"
install -m 0644 "$XFCE_CONFIG_DIR/xfce4-desktop.xml" "$LIVE_XFCE_CONFIG/xfce4-desktop.xml"
chroot "$ROOTFS_DIR" chown -R "$LIVE_USER:$LIVE_USER" "/home/$LIVE_USER/.config"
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
log "[04/08] PRO LINUX identity, live user and XFCE login configured."
log "Live account: $LIVE_USER (password configured in config/build.conf)"
