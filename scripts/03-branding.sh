#!/usr/bin/env bash
set -Eeuo pipefail
mkdir -p config/hooks/live
cat > config/hooks/live/0100-pro-linux-branding.hook.chroot <<'HOOK'
#!/bin/sh
set -e
cat > /etc/os-release <<'EOF'
PRETTY_NAME="PRO LINUX"
NAME="PRO LINUX"
ID=prolinux
ID_LIKE=debian
VERSION="1.0"
VERSION_ID="1.0"
HOME_URL="https://github.com/Abderrahmane-bidi/pro-linux"
SUPPORT_URL="https://github.com/Abderrahmane-bidi/pro-linux/issues"
EOF
printf '%s\n' 'PRO LINUX' > /etc/hostname
printf '%s\n' 'PRO LINUX — Power • Speed • Freedom' > /etc/issue
printf '%s\n' 'Welcome to PRO LINUX — Power • Speed • Freedom' > /etc/motd
HOOK
chmod 0755 config/hooks/live/0100-pro-linux-branding.hook.chroot
echo "[03/08] PRO LINUX identity hook prepared."
