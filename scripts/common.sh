#!/usr/bin/env bash
set -Eeuo pipefail
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT_DIR/config/build.conf"
WORK_DIR="$ROOT_DIR/work"
ROOTFS_DIR="$WORK_DIR/rootfs"
ISO_DIR="$WORK_DIR/iso"
OUTPUT_DIR="$ROOT_DIR/output"
LOG_DIR="$ROOT_DIR/logs"
ISO_PATH="$OUTPUT_DIR/$ISO_FILENAME"
log() { printf '[%s] %s\n' "$(date -u '+%Y-%m-%d %H:%M:%S')" "$*"; }
die() { echo "ERROR: $*" >&2; exit 1; }
require_root() { [[ "$EUID" -eq 0 ]] || die "Run with: sudo bash build.sh"; }
run_stage() { local script="$1"; log "PRO BUILD SYSTEM :: $script"; bash "$ROOT_DIR/scripts/$script"; }
mount_chroot() {
  [[ -d "$ROOTFS_DIR" ]] || die "Root filesystem not found: $ROOTFS_DIR"
  mkdir -p "$ROOTFS_DIR/dev" "$ROOTFS_DIR/proc" "$ROOTFS_DIR/sys"
  mount --rbind /dev "$ROOTFS_DIR/dev"
  mount --make-rslave "$ROOTFS_DIR/dev"
  mount -t proc proc "$ROOTFS_DIR/proc"
  mount -t sysfs sysfs "$ROOTFS_DIR/sys"
}
unmount_chroot() {
  [[ -d "$ROOTFS_DIR" ]] || return 0
  for target in "$ROOTFS_DIR/sys" "$ROOTFS_DIR/proc" "$ROOTFS_DIR/dev"; do
    if mountpoint -q "$target"; then
      umount -R "$target" 2>/dev/null || umount -lf "$target" 2>/dev/null || true
    fi
  done
}
run_chroot() { chroot "$ROOTFS_DIR" /usr/bin/env "$@"; }
