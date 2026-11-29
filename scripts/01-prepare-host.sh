#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
  debootstrap squashfs-tools xorriso \
  grub-common grub-pc-bin grub-efi-amd64-bin \
  mtools dosfstools ca-certificates
for command_name in debootstrap mksquashfs xorriso grub-mkrescue; do
  command -v "$command_name" >/dev/null 2>&1 || die "Required host tool missing: $command_name"
done
log "[01/08] Host tools are ready."
