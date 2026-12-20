#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root

[[ -s "$ISO_PATH" ]] || die "ISO not found: $ISO_PATH"
QEMU_BIN="$(command -v qemu-system-x86_64 || true)"
[[ -n "$QEMU_BIN" ]] || die "qemu-system-x86_64 is not installed."

OVMF_CODE=""
OVMF_VARS=""
for base in /usr/share/OVMF /usr/share/ovmf; do
  if [[ -s "$base/OVMF_CODE_4M.fd" && -s "$base/OVMF_VARS_4M.fd" ]]; then
    OVMF_CODE="$base/OVMF_CODE_4M.fd"
    OVMF_VARS="$base/OVMF_VARS_4M.fd"
    break
  fi
  if [[ -s "$base/OVMF_CODE.fd" && -s "$base/OVMF_VARS.fd" ]]; then
    OVMF_CODE="$base/OVMF_CODE.fd"
    OVMF_VARS="$base/OVMF_VARS.fd"
    break
  fi
done
[[ -n "$OVMF_CODE" && -n "$OVMF_VARS" ]] || die "A matching OVMF_CODE/OVMF_VARS firmware pair was not found."

mkdir -p "$LOG_DIR"
BOOT_LOG="$LOG_DIR/qemu-uefi-boot.log"
VARS_COPY="$(mktemp "$LOG_DIR/ovmf-vars-XXXXXX.fd")"
cleanup() { rm -f "$VARS_COPY"; }
trap cleanup EXIT
cp "$OVMF_VARS" "$VARS_COPY"

log "Starting PRO LINUX UEFI boot test in QEMU."
set +e
timeout --signal=TERM --kill-after=15s 300s "$QEMU_BIN" \
  -machine accel=tcg \
  -cpu max -m 4096 -smp 2 \
  -drive "if=pflash,format=raw,readonly=on,file=$OVMF_CODE" \
  -drive "if=pflash,format=raw,file=$VARS_COPY" \
  -cdrom "$ISO_PATH" -boot order=d \
  -display none -serial stdio -monitor none -no-reboot \
  >"$BOOT_LOG" 2>&1
QEMU_STATUS=$?
set -e

if grep -Eqi 'login:[[:space:]]* "$BOOT_LOG"; then
  log "QEMU UEFI boot test PASSED: the live system reached a login prompt."
  exit 0
fi

echo "----- QEMU UEFI boot log (last 100 lines) -----" >&2
tail -n 100 "$BOOT_LOG" >&2 || true
if [[ "$QEMU_STATUS" -eq 124 || "$QEMU_STATUS" -eq 137 ]]; then
  die "QEMU UEFI test timed out before a login prompt appeared."
fi
die "QEMU UEFI test exited (status $QEMU_STATUS) before a login prompt appeared."
 "$BOOT_LOG"; then
  log "QEMU UEFI boot test PASSED: the live system reached a login prompt."
  exit 0
fi

echo "----- QEMU UEFI boot log (last 100 lines) -----" >&2
tail -n 100 "$BOOT_LOG" >&2 || true
if [[ "$QEMU_STATUS" -eq 124 || "$QEMU_STATUS" -eq 137 ]]; then
  die "QEMU UEFI test timed out before a login prompt appeared."
fi
die "QEMU UEFI test exited (status $QEMU_STATUS) before a login prompt appeared."
