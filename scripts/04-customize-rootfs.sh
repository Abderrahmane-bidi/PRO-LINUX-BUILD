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
printf '%s\n' "pro-linux" > "$ROOTFS_DIR/etc/hostname"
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
EDITION="Wine Edition"
FOUNDER_AND_CREATOR="Abderrahmane Bidi"
SLOGAN="Power • Speed • Freedom"
EOF
printf '%s\n' "$DISTRO_NAME $DISTRO_VERSION" "Based on Debian GNU/Linux 13 $DISTRO_CODENAME" "Power • Speed • Freedom" > "$ROOTFS_DIR/etc/issue"
cat > "$ROOTFS_DIR/etc/motd" <<'EOF'
PRO LINUX Wine Edition — Power • Speed • Freedom
Windows application compatibility is provided by Wine.
Welcome to your PRO LINUX live session.
EOF
mkdir -p "$ROOTFS_DIR/usr/share/applications"
cat > "$ROOTFS_DIR/usr/share/applications/pro-linux-winecfg.desktop" <<'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=Wine Configuration
Comment=Configure Windows application compatibility with Wine
Exec=winecfg
Icon=wine
Terminal=false
Categories=Settings;System;
EOF
log "[04/08] PRO LINUX Wine Edition identity, live user, XFCE and Wine launcher configured."
log "Live account: $LIVE_USER (password configured in config/build.conf)"
