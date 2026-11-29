#!/usr/bin/env bash
set -Eeuo pipefail
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "$ROOT_DIR/scripts/common.sh"
require_root
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/build-$(date -u +%Y%m%d-%H%M%S).log"
exec > >(tee -a "$LOG_FILE") 2>&1
cleanup() { unmount_chroot || true; }
trap cleanup EXIT
unmount_chroot
log "PRO LINUX — Power • Speed • Freedom"
log "Base: Debian GNU/Linux 13 ($DEBIAN_SUITE), architecture: $ARCH"
log "Build started: $(date -u --iso-8601=seconds)"
run_stage 01-prepare-host.sh
run_stage 02-bootstrap-base.sh
run_stage 03-install-packages.sh
run_stage 04-customize-rootfs.sh
run_stage 05-build-filesystem.sh
run_stage 06-prepare-boot.sh
run_stage 07-build-iso.sh
run_stage 08-verify-iso.sh
log "PRO BUILD SYSTEM finished successfully."
log "ISO: $ISO_PATH"
log "Log: $LOG_FILE"
