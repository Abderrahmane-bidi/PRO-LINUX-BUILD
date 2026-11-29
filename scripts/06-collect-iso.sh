#!/usr/bin/env bash
set -Eeuo pipefail
mkdir -p output
shopt -s nullglob
images=(pro-linux*.iso)
if (( ${#images[@]} == 0 )); then
  echo "No pro-linux ISO was produced in the repository root." >&2
  exit 1
fi
for image in "${images[@]}"; do
  mv -- "$image" output/
done
echo "[06/08] ISO moved into output/."
