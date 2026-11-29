#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if [[ "${EUID}" -ne 0 ]]; then
  echo "PRO BUILD SYSTEM must run as root: sudo bash build.sh" >&2
  exit 1
fi

LOG_DIR="$ROOT_DIR/logs"
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/build-$(date -u +%Y%m%d-%H%M%S).log"
exec > >(tee -a "$LOG_FILE") 2>&1

run_stage() {
  local script="$1"
  echo
  echo "=================================================="
  echo "PRO BUILD SYSTEM :: $script"
  echo "=================================================="
  bash "$ROOT_DIR/scripts/$script"
}

echo "PRO LINUX — Power • Speed • Freedom"
echo "Build started: $(date -u --iso-8601=seconds)"

run_stage 01-prepare-host.sh
run_stage 02-packages.sh
run_stage 03-branding.sh
run_stage 04-configure.sh
run_stage 05-build-iso.sh
run_stage 06-collect-iso.sh
run_stage 07-checksums.sh
run_stage 08-test-iso.sh

echo
echo "PRO BUILD SYSTEM finished."
echo "Artifacts: $ROOT_DIR/output/"
echo "Build log: $LOG_FILE"
