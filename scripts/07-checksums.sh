#!/usr/bin/env bash
set -Eeuo pipefail
shopt -s nullglob
images=(output/*.iso)
(( ${#images[@]} > 0 )) || { echo "No ISO found in output/." >&2; exit 1; }
for image in "${images[@]}"; do
  sha256sum "$image" > "$image.sha256"
done
echo "[07/08] SHA-256 checksum files generated."
