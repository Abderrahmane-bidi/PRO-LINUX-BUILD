
#!/bin/bash
set -Eeuo pipefail

echo "================================"
echo " PRO LINUX - Debian XFCE"
echo "================================"

export DEBIAN_FRONTEND=noninteractive

apt-get update
apt-get install -y \
  live-build \
  debootstrap \
  squashfs-tools \
  xorriso \
  coreutils \
  bash

mkdir -p config/package-lists

cat > config/package-lists/pro-linux.list.chroot <<'EOF'
live-boot
live-config
live-config-systemd
systemd-sysv
xfce4
xfce4-goodies
lightdm
thunar
firefox-esr
network-manager
network-manager-gnome
sudo
nano
wget
curl
git
bash-completion
fonts-dejavu
locales
desktop-base
EOF

lb config \
  --distribution stable \
  --architectures amd64 \
  --binary-images iso-hybrid \
  --archive-areas "main contrib non-free non-free-firmware" \
  --debian-installer none

lb build

echo "PRO LINUX build finished."
