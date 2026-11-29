#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
unmount_chroot
rm -rf -- "$ROOTFS_DIR" "$ISO_DIR"
mkdir -p "$ROOTFS_DIR" "$ISO_DIR/live" "$OUTPUT_DIR"
log "[02/08] Bootstrapping Debian $DEBIAN_SUITE ($ARCH)"
debootstrap \
  --arch="$ARCH" \
  --variant=minbase \
  --components="$DEBOOTSTRAP_COMPONENTS" \
  --include=ca-certificates,gnupg \
  "$DEBIAN_SUITE" "$ROOTFS_DIR" "$DEBIAN_MIRROR"
cp -L /etc/resolv.conf "$ROOTFS_DIR/etc/resolv.conf"
cat > "$ROOTFS_DIR/etc/apt/sources.list" <<EOF
deb $DEBIAN_MIRROR $DEBIAN_SUITE $APT_COMPONENTS
deb $DEBIAN_MIRROR $DEBIAN_SUITE-updates $APT_COMPONENTS
deb $SECURITY_MIRROR $DEBIAN_SUITE-security $APT_COMPONENTS
EOF
log "[02/08] Debian base system created at $ROOTFS_DIR"
