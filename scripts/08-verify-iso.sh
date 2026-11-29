#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
[[ -s "$ISO_PATH" ]] || die "ISO not found: $ISO_PATH"
for command_name in xorriso unsquashfs sha256sum; do
  command -v "$command_name" >/dev/null 2>&1 || die "Missing verification tool: $command_name"
done
live_listing="$LOG_DIR/iso-live-files.txt"
boot_report="$LOG_DIR/iso-boot-report.txt"
xorriso -indev "$ISO_PATH" -ls /live > "$live_listing" 2>&1
for expected in vmlinuz initrd.img filesystem.squashfs; do
  grep -q "$expected" "$live_listing" || die "ISO is missing /live/$expected"
done
xorriso -indev "$ISO_PATH" -report_el_torito plain > "$boot_report" 2>&1
grep -Eqi 'BIOS' "$boot_report" || die "BIOS El Torito entry was not detected."
grep -Eqi 'UEFI|EFI' "$boot_report" || die "UEFI El Torito entry was not detected."
unsquashfs -s "$ISO_DIR/live/filesystem.squashfs" > "$LOG_DIR/squashfs-report.txt" 2>&1
sha256sum "$ISO_PATH" > "$ISO_PATH.sha256"
log "[08/08] ISO structure and SquashFS checks passed."
log "ISO size: $(du -h "$ISO_PATH" | awk '{print $1}')"
log "SHA-256: $(cut -d ' ' -f1 "$ISO_PATH.sha256")"
log "A full interactive boot test in a virtual machine is still required before public release."
