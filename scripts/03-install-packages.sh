#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
[[ -d "$ROOTFS_DIR" ]] || die "Run stage 02 first."
packages=()
while IFS= read -r package_name || [[ -n "$package_name" ]]; do
  package_name="${package_name%%#*}"
  package_name="${package_name//[[:space:]]/}"
  [[ -n "$package_name" ]] && packages+=("$package_name")
done < "$ROOT_DIR/config/packages.list"
(( ${#packages[@]} > 0 )) || die "No packages found in config/packages.list"
mount_chroot
trap unmount_chroot EXIT
printf '%s\n' 'lightdm shared/default-x-display-manager select lightdm' \
  | chroot "$ROOTFS_DIR" debconf-set-selections
if [[ "${ENABLE_WINE:-false}" == "true" ]]; then
  log "Enabling i386 multiarch for 32-bit Windows application compatibility."
  run_chroot dpkg --add-architecture i386
fi
run_chroot env DEBIAN_FRONTEND=noninteractive apt-get update
log "[03/08] Installing ${#packages[@]} packages for $DISTRO_NAME"
run_chroot env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${packages[@]}"
run_chroot systemctl enable lightdm.service
for locale_line in "en_US.UTF-8 UTF-8" "ar_DZ.UTF-8 UTF-8" "fr_FR.UTF-8 UTF-8"; do
  grep -qxF "$locale_line" "$ROOTFS_DIR/etc/locale.gen" \
    || printf '%s\n' "$locale_line" >> "$ROOTFS_DIR/etc/locale.gen"
done
run_chroot locale-gen
run_chroot update-initramfs -u -k all || run_chroot update-initramfs -c -k all
compgen -G "$ROOTFS_DIR/boot/initrd.img-*" >/dev/null || die "No initramfs was generated."
run_chroot apt-get clean
log "[03/08] Desktop packages and live boot components installed."
