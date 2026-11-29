#!/usr/bin/env bash
set -Eeuo pipefail
command -v xorriso >/dev/null 2>&1 || { echo "xorriso is missing." >&2; exit 1; }
shopt -s nullglob
images=(output/*.iso)
(( ${#images[@]} > 0 )) || { echo "No ISO found in output/." >&2; exit 1; }
for image in "${images[@]}"; do
  echo "Checking: $image"
  xorriso -indev "$image" -find / -name filesystem.squashfs -print 2>&1 | grep -q 'filesystem.squashfs' || {
    echo "Live SquashFS was not found in $image." >&2
    exit 1
  }
  test -s "$image"
done
echo "[08/08] ISO structure checks passed. A real VM boot test is still recommended."
