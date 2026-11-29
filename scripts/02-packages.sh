#!/usr/bin/env bash
set -Eeuo pipefail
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
vim-tiny
wget
curl
git
bash-completion
fonts-dejavu
locales
desktop-base
EOF
echo "[02/08] PRO LINUX package selection written."
