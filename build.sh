
#!/usr/bin/env bash
set -Eeuo pipefail

echo "================================"
echo "   PRO LINUX - ISO BUILD"
echo "   Debian + XFCE"
echo "================================"

sudo apt-get update
sudo apt-get install -y live-build debootstrap squashfs-tools xorriso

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
vim
wget
curl
git
bash-completion
fonts-dejavu
locales
desktop-base
EOF

sudo lb config \
  --distribution stable \
  --architectures amd64 \
  --binary-images iso-hybrid \
  --archive-areas "main contrib non-free non-free-firmware" \
  --debian-installer none

sudo lb build

echo "PRO LINUX build finished."
