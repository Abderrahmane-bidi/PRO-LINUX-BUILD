#!/usr/bin/env bash
set -Eeuo pipefail
lb config \
  --mode debian \
  --distribution stable \
  --architectures amd64 \
  --binary-images iso-hybrid \
  --archive-areas "main contrib non-free non-free-firmware" \
  --debian-installer none \
  --image-name pro-linux \
  --iso-application "PRO LINUX" \
  --iso-publisher "PRO LINUX Project" \
  --iso-volume "PRO_LINUX" \
  --bootappend-live "boot=live components username=pro"
echo "[04/08] Debian Live configuration generated."
