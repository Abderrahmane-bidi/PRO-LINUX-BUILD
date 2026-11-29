#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
[[ -d "$ROOTFS_DIR" ]] || die "Root filesystem is missing."
unmount_chroot
rm -rf "$ROOTFS_DIR/var/lib/apt/lists/"* "$ROOTFS_DIR/var/cache/apt/archives/"*
find "$ROOTFS_DIR/var/log" -type f -exec truncate -s 0 {} \; 2>/dev/null || true
find "$ROOTFS_DIR/tmp" -mindepth 1 -delete 2>/dev/null || true
find "$ROOTFS_DIR/var/tmp" -mindepth 1 -delete 2>/dev/null || true
: > "$ROOTFS_DIR/etc/machine-id"
rm -f "$ROOTFS_DIR/var/lib/dbus/machine-id"
mapfile -t kernels < <(find "$ROOTFS_DIR/boot" -maxdepth 1 -type f -name 'vmlinuz-*' | sort -V)
(( ${#kernels[@]} > 0 )) || die "No Linux kernel found in the root filesystem."
kernel_file="${kernels[${#kernels[@]}-1]}"
kernel_version="${kernel_file##*/vmlinuz-}"
initrd_file="$ROOTFS_DIR/boot/initrd.img-$kernel_version"
[[ -s "$initrd_file" ]] || die "Matching initramfs is missing: $initrd_file"
mkdir -p "$ISO_DIR/live"
cp "$kernel_file" "$ISO_DIR/live/vmlinuz"
cp "$initrd_file" "$ISO_DIR/live/initrd.img"
rm -f "$ISO_DIR/live/filesystem.squashfs"
log "[05/08] Compressing Debian root filesystem with XZ."
mksquashfs "$ROOTFS_DIR" "$ISO_DIR/live/filesystem.squashfs" \
  -comp xz -b 1M -noappend -wildcards -e boot
[[ -s "$ISO_DIR/live/filesystem.squashfs" ]] || die "SquashFS image was not created."
log "[05/08] SquashFS ready; kernel version: $kernel_version"
