#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
[[ -s "$ISO_PATH" ]] || die "ISO not found: $ISO_PATH"
QEMU_BIN="$(command -v qemu-system-x86_64 || true)"
[[ -n "$QEMU_BIN" ]] || die "qemu-system-x86_64 is not installed."
mkdir -p "$LOG_DIR"
BOOT_LOG="$LOG_DIR/qemu-bios-boot.log"
log "Starting PRO LINUX BIOS boot test in QEMU."
set +e
timeout --signal=TERM --kill-after=15s 300s "$QEMU_BIN" \
  -machine accel=tcg \
  -cpu max -m 4096 -smp 2 \
  -cdrom "$ISO_PATH" -boot order=d \
  -display none -serial stdio -monitor none -no-reboot \
  >"$BOOT_LOG" 2>&1
QEMU_STATUS=$?
set -e
if grep -Eqi 'login:[[:space:]]* "$BOOT_LOG"; then
  log "QEMU BIOS boot test PASSED: the live system reached a login prompt."
  exit 0
fi
echo "----- QEMU boot log (last 100 lines) -----" >&2
tail -n 100 "$BOOT_LOG" >&2 || true
if [[ "$QEMU_STATUS" -eq 124 || "$QEMU_STATUS" -eq 137 ]]; then
  die "QEMU timed out before a login prompt appeared."
fi
die "QEMU exited (status $QEMU_STATUS) before a login prompt appeared."
 "$BOOT_LOG"; then
  log "QEMU BIOS boot test PASSED: the live system reached a login prompt."
  exit 0
fi
echo "----- QEMU boot log (last 100 lines) -----" >&2
tail -n 100 "$BOOT_LOG" >&2 || true
if [[ "$QEMU_STATUS" -eq 124 || "$QEMU_STATUS" -eq 137 ]]; then
  die "QEMU timed out before a login prompt appeared."
fi
die "QEMU exited (status $QEMU_STATUS) before a login prompt appeared."
