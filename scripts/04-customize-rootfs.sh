#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname "$0")/common.sh"
require_root
[[ -d "$ROOTFS_DIR" ]] || die "Run stage 02 first."
groups_to_add="sudo"
for group_name in audio video plugdev netdev; do
  if grep -q "^${group_name}:" "$ROOTFS_DIR/etc/group"; then
    groups_to_add="$groups_to_add,$group_name"
  fi
done
if ! chroot "$ROOTFS_DIR" id "$LIVE_USER" >/dev/null 2>&1; then
  chroot "$ROOTFS_DIR" useradd --create-home --shell /bin/bash --groups "$groups_to_add" "$LIVE_USER"
else
  chroot "$ROOTFS_DIR" usermod --append --groups "$groups_to_add" "$LIVE_USER"
fi
printf '%s:%s\n' "$LIVE_USER" "$LIVE_PASSWORD" | chroot "$ROOTFS_DIR" chpasswd
mkdir -p "$ROOTFS_DIR/etc/lightdm" "$ROOTFS_DIR/etc/sudoers.d"
cat > "$ROOTFS_DIR/etc/lightdm/lightdm.conf" <<EOF
[Seat:*]
autologin-user=$LIVE_USER
autologin-user-timeout=0
autologin-session=xfce
greeter-session=lightdm-gtk-greeter
user-session=xfce
allow-guest=false
EOF
cat > "$ROOTFS_DIR/etc/sudoers.d/90-pro-linux-live" <<EOF
$LIVE_USER ALL=(ALL:ALL) NOPASSWD: ALL
EOF
chmod 0440 "$ROOTFS_DIR/etc/sudoers.d/90-pro-linux-live"
printf '%s\n' 'pro-linux' > "$ROOTFS_DIR/etc/hostname"
cat > "$ROOTFS_DIR/etc/hosts" <<'EOF'
127.0.0.1 localhost
127.0.1.1 pro-linux
::1 localhost ip6-localhost ip6-loopback
EOF
cat > "$ROOTFS_DIR/etc/pro-linux-release" <<EOF
NAME="$DISTRO_NAME"
VERSION="$DISTRO_VERSION"
BASE="Debian GNU/Linux 13 ($DISTRO_CODENAME)"
ARCHITECTURE="$ARCH"
FOUNDER_AND_CREATOR="Abderrahmane Bidi"
SLOGAN="Power • Speed • Freedom"
EOF
printf '%s\n' "PRO LINUX $DISTRO_VERSION" "Based on Debian GNU/Linux 13 $DISTRO_CODENAME" "Power • Speed • Freedom" > "$ROOTFS_DIR/etc/issue"
# Set the system-wide OS identity used by Settings, About dialogs and applications.
mkdir -p "$ROOTFS_DIR/usr/lib"
cat > "$ROOTFS_DIR/usr/lib/os-release" <<EOF
NAME="$DISTRO_NAME"
PRETTY_NAME="$DISTRO_NAME $DISTRO_VERSION ($DISTRO_CODENAME)"
VERSION="$DISTRO_VERSION ($DISTRO_CODENAME)"
VERSION_ID="$DISTRO_VERSION"
VERSION_CODENAME="trixie"
ID="prolinux"
ID_LIKE="debian"
HOME_URL="https://abderrahmane-bidi.github.io/pro-linux/"
SUPPORT_URL="https://github.com/Abderrahmane-bidi/pro-linux"
BUG_REPORT_URL="https://github.com/Abderrahmane-bidi/PRO-LINUX-BUILD/issues"
ANSI_COLOR="1;34"
LOGO="debian-logo"
EOF
if [[ ! -L "$ROOTFS_DIR/etc/os-release" ]]; then
  cp "$ROOTFS_DIR/usr/lib/os-release" "$ROOTFS_DIR/etc/os-release"
fi
cat > "$ROOTFS_DIR/etc/motd" <<'EOF'
PRO LINUX — Power • Speed • Freedom
Welcome to your PRO LINUX live session.
EOF
# Configure Calamares as the PRO LINUX graphical installer.
if [[ -f "$ROOTFS_DIR/etc/calamares/settings.conf" ]]; then
  # Create a dedicated PRO LINUX Calamares brand from Debian's packaged theme.
  # Keep the known-good Debian module sequence; only replace the installer identity.
  DEBIAN_BRANDING="$ROOTFS_DIR/usr/share/calamares/branding/debian"
  PRO_BRANDING="$ROOTFS_DIR/usr/share/calamares/branding/pro-linux"
  if [[ -d "$DEBIAN_BRANDING" && -f "$DEBIAN_BRANDING/branding.desc" ]]; then
    rm -rf "$PRO_BRANDING"
    cp -a "$DEBIAN_BRANDING" "$PRO_BRANDING"
    BRANDING_DESC="$PRO_BRANDING/branding.desc"
    sed -i -E \
      -e 's/^( *productName:).*/\1 PRO LINUX/' \
      -e 's/^( *shortProductName:).*/\1 PRO LINUX/' \
      -e "s/^( *version:).*/\\1 $DISTRO_VERSION/" \
      -e "s/^( *shortVersion:).*/\\1 $DISTRO_VERSION/" \
      -e "s/^( *versionedName:).*/\\1 PRO LINUX $DISTRO_VERSION/" \
      -e "s/^( *shortVersionedName:).*/\\1 PRO LINUX $DISTRO_VERSION/" \
      -e 's/^( *bootloaderEntryName:).*/\1 PRO LINUX/' \
      "$BRANDING_DESC"
    sed -i 's/^branding: debian$/branding: pro-linux/' "$ROOTFS_DIR/etc/calamares/settings.conf"
  else
    log "WARNING: Debian Calamares branding files not found; retaining packaged branding."
  fi
  # Keep the tested Debian Calamares module sequence, but require a final confirmation
  # before any disk-writing installation jobs are executed.
  if grep -q '^prompt-install:' "$ROOTFS_DIR/etc/calamares/settings.conf"; then
    sed -i 's/^prompt-install:.*/prompt-install: true/' "$ROOTFS_DIR/etc/calamares/settings.conf"
  else
    printf '\nprompt-install: true\n' >> "$ROOTFS_DIR/etc/calamares/settings.conf"
  fi
  if [[ -f "$ROOTFS_DIR/etc/calamares/modules/partition.conf" ]]; then
    if grep -q '^initialPartitioningChoice:' "$ROOTFS_DIR/etc/calamares/modules/partition.conf"; then
      sed -i 's/^initialPartitioningChoice:.*/initialPartitioningChoice: none/' "$ROOTFS_DIR/etc/calamares/modules/partition.conf"
    else
      printf '\ninitialPartitioningChoice: none\n' >> "$ROOTFS_DIR/etc/calamares/modules/partition.conf"
    fi
  else
    mkdir -p "$ROOTFS_DIR/etc/calamares/modules"
    printf 'initialPartitioningChoice: none\n' > "$ROOTFS_DIR/etc/calamares/modules/partition.conf"
  fi
  rm -f "$ROOTFS_DIR/etc/xdg/autostart/calamares-desktop-icon.desktop"
  rm -f "$ROOTFS_DIR/usr/share/applications/calamares-install-debian.desktop"
  mkdir -p "$ROOTFS_DIR/usr/share/applications" "$ROOTFS_DIR/home/$LIVE_USER/Desktop"
  cat > "$ROOTFS_DIR/usr/share/applications/pro-linux-installer.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Install PRO LINUX
Name[ar]=تثبيت PRO LINUX
Name[fr]=Installer PRO LINUX
Comment=Install PRO LINUX on your computer
Comment[ar]=تثبيت نظام PRO LINUX على الحاسوب
Exec=pkexec calamares
Icon=system-software-install
Terminal=false
Categories=System;
StartupNotify=true
DESKTOP
  cp "$ROOTFS_DIR/usr/share/applications/pro-linux-installer.desktop" "$ROOTFS_DIR/home/$LIVE_USER/Desktop/"
  chroot "$ROOTFS_DIR" chown -R "$LIVE_USER:$LIVE_USER" "/home/$LIVE_USER/Desktop"
  chmod 0755 "$ROOTFS_DIR/usr/share/applications/pro-linux-installer.desktop" "$ROOTFS_DIR/home/$LIVE_USER/Desktop/pro-linux-installer.desktop"
fi
# Install the lightweight PRO STORE application manager.
PRO_STORE_SOURCE="$ROOT_DIR/apps/pro-store"
PRO_STORE_TARGET="$ROOTFS_DIR/usr/share/pro-store"
if [[ -f "$PRO_STORE_SOURCE/pro-store.py" && -f "$PRO_STORE_SOURCE/pro-store.desktop" ]]; then
  mkdir -p "$PRO_STORE_TARGET" "$ROOTFS_DIR/usr/local/bin" "$ROOTFS_DIR/usr/share/applications"
  install -m 0755 "$PRO_STORE_SOURCE/pro-store.py" "$PRO_STORE_TARGET/pro-store.py"
  install -m 0644 "$PRO_STORE_SOURCE/pro-store.desktop" "$ROOTFS_DIR/usr/share/applications/pro-store.desktop"
  cat > "$ROOTFS_DIR/usr/local/bin/pro-store" <<'PROSTORE'
#!/usr/bin/env bash
exec /usr/bin/python3 /usr/share/pro-store/pro-store.py "$@"
PROSTORE
  chmod 0755 "$ROOTFS_DIR/usr/local/bin/pro-store"
else
  die "PRO STORE source files are missing."
fi
# Install the three PRO desktop utilities.
install_pro_app() {
  local app="$1" executable="$2"
  local source_dir="$ROOT_DIR/apps/$app"
  local target_dir="$ROOTFS_DIR/usr/share/$app"
  [[ -f "$source_dir/$executable.py" && -f "$source_dir/$executable.desktop" ]] || die "Missing $app application files."
  mkdir -p "$target_dir" "$ROOTFS_DIR/usr/local/bin" "$ROOTFS_DIR/usr/share/applications"
  install -m 0755 "$source_dir/$executable.py" "$target_dir/$executable.py"
  install -m 0644 "$source_dir/$executable.desktop" "$ROOTFS_DIR/usr/share/applications/$executable.desktop"
  cat > "$ROOTFS_DIR/usr/local/bin/$executable" <<EOF
#!/usr/bin/env bash
exec /usr/bin/python3 /usr/share/$app/$executable.py "\$@"
EOF
  chmod 0755 "$ROOTFS_DIR/usr/local/bin/$executable"
}
install_pro_app "pro-control-center" "pro-control-center"
install_pro_app "pro-terminal" "pro-terminal"
install_pro_app "pro-memory" "pro-memory"
install_pro_app "pro-welcome" "pro-welcome"
install_pro_app "pro-settings" "pro-settings"

# Install the official PRO LINUX wallpaper and GTK theme.
BRANDING_SOURCE="$ROOT_DIR/assets/branding"
install -d "$ROOTFS_DIR/usr/share/backgrounds/pro-linux" "$ROOTFS_DIR/usr/share/icons/hicolor/scalable/apps"
install -m 0644 "$BRANDING_SOURCE/pro-linux-wallpaper.svg" "$ROOTFS_DIR/usr/share/backgrounds/pro-linux/pro-linux-wallpaper.svg"
install -m 0644 "$BRANDING_SOURCE/pro-linux-icon.svg" "$ROOTFS_DIR/usr/share/icons/hicolor/scalable/apps/pro-linux.svg"
install -d "$ROOTFS_DIR/usr/share/themes/PRO-LINUX"
cp -a "$BRANDING_SOURCE/theme/." "$ROOTFS_DIR/usr/share/themes/PRO-LINUX/"
# Default XFCE appearance for the live user and newly created users.
for HOME_DIR in "$ROOTFS_DIR/etc/skel" "$ROOTFS_DIR/home/$LIVE_USER"; do
  install -d "$HOME_DIR/.config/xfce4/xfconf/xfce-perchannel-xml"
  cat > "$HOME_DIR/.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml" <<'XSETTINGS'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xsettings" version="1.0">
  <property name="Net" type="empty">
    <property name="ThemeName" type="string" value="PRO-LINUX"/>
    <property name="IconThemeName" type="string" value="hicolor"/>
  </property>
</channel>
XSETTINGS
  cat > "$HOME_DIR/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml" <<'DESKTOPCFG'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-desktop" version="1.0">
  <property name="backdrop" type="empty">
    <property name="screen0" type="empty">
      <property name="monitor0" type="empty">
        <property name="workspace0" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/pro-linux/pro-linux-wallpaper.svg"/>
          <property name="image-style" type="int" value="5"/>
        </property>
      </property>
    </property>
  </property>
</channel>
DESKTOPCFG
done
chroot "$ROOTFS_DIR" chown -R "$LIVE_USER:$LIVE_USER" "/home/$LIVE_USER/.config"
# Show the welcome guide once for each user's first XFCE login.
install -d "$ROOTFS_DIR/etc/xdg/autostart"
cat > "$ROOTFS_DIR/etc/xdg/autostart/pro-welcome.desktop" <<'WELCOME'
[Desktop Entry]
Type=Application
Name=PRO Welcome
Name[ar]=مرحباً بك في PRO LINUX
Name[fr]=Bienvenue dans PRO LINUX
Exec=/usr/local/bin/pro-welcome --first-run
OnlyShowIn=XFCE;
Terminal=false
X-GNOME-Autostart-enabled=true
WELCOME
log "[04/08] PRO LINUX identity, live user, welcome apps and branded XFCE desktop configured."
log "Live account: $LIVE_USER (password configured in config/build.conf)"
