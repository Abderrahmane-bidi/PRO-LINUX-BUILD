#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
for required_file in "$ISO_DIR/live/vmlinuz" "$ISO_DIR/live/initrd.img" "$ISO_DIR/live/filesystem.squashfs"; do
  [[ -s "$required_file" ]] || die "Missing boot input: $required_file"
done
mkdir -p "$ISO_DIR/boot/grub"
cat > "$ISO_DIR/boot/grub/grub.cfg" <<EOF
set default=0
set timeout=7
menuentry "Start PRO LINUX (Debian 13 Trixie)" {
    search --no-floppy --file --set=root /live/vmlinuz
    linux /live/vmlinuz boot=live components username=$LIVE_USER hostname=pro-linux console=tty0 console=ttyS0,115200n8 systemd.show_status=1
    initrd /live/initrd.img
}
menuentry "PRO LINUX - Safe Graphics" {
    search --no-floppy --file --set=root /live/vmlinuz
    linux /live/vmlinuz boot=live components username=$LIVE_USER hostname=pro-linux nomodeset
    initrd /live/initrd.img
}
EOF
command -v grub-mkrescue >/dev/null 2>&1 || die "grub-mkrescue is not installed."
log "[06/08] GRUB menu prepared for BIOS and UEFI, with serial console support."
