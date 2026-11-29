#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
[[ -s "$ISO_DIR/boot/grub/grub.cfg" ]] || die "GRUB configuration is missing."
mkdir -p "$OUTPUT_DIR"
rm -f "$ISO_PATH"
log "[07/08] Creating hybrid BIOS/UEFI ISO with GRUB."
grub-mkrescue --output="$ISO_PATH" "$ISO_DIR"
[[ -s "$ISO_PATH" ]] || die "ISO creation failed."
log "[07/08] ISO created: $ISO_PATH"
