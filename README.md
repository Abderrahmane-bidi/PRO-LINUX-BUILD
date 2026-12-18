# PRO BUILD SYSTEM

Official build framework for **PRO LINUX**.

**PRO LINUX — Power • Speed • Freedom**

Current development line: **PRO LINUX 1.2 Gold Edition** (temporary gold visual identity; Debian 13 Trixie, XFCE, AMD64).

## Base system

- **Distribution:** Debian GNU/Linux 13 (Trixie), current stable
- **Architecture:** AMD64
- **Desktop:** XFCE 4
- **Build engine:** debootstrap + chroot + SquashFS
- **Boot:** GRUB 2 for BIOS and UEFI
- **Live system:** Debian live-boot and live-config

The base suite and package selection are maintained in **config/build.conf** and **config/packages.list**.

## Build stages

| Stage | Script | Responsibility |
|---|---|---|
| 01 | scripts/01-prepare-host.sh | Install host-side build tools |
| 02 | scripts/02-bootstrap-base.sh | Create a clean Debian Trixie root filesystem using debootstrap |
| 03 | scripts/03-install-packages.sh | Install Linux kernel, live boot, XFCE, browser, firmware and utilities |
| 04 | scripts/04-customize-rootfs.sh | Configure the PRO LINUX identity, live account and LightDM |
| 05 | scripts/05-build-filesystem.sh | Prepare kernel/initramfs and generate compressed SquashFS |
| 06 | scripts/06-prepare-boot.sh | Write GRUB boot entries |
| 07 | scripts/07-build-iso.sh | Create the bootable ISO using grub-mkrescue |
| 08 | scripts/08-verify-iso.sh | Verify live files, BIOS/UEFI boot entries, SquashFS and checksum |

## Build locally

On a Debian/Ubuntu AMD64 host with internet access and sufficient free disk space:

**sudo bash build.sh**

Generated files:
- output/PRO-LINUX-<version>-trixie-amd64.iso
- output/PRO-LINUX-<version>-trixie-amd64.iso.sha256
- Timestamped logs in logs/

## GitHub Actions

Open **Actions → PRO LINUX Trixie ISO Build → Run workflow**. The workflow builds on `main` and `development/pro-linux-1.1 (PRO LINUX 1.2 Gold Edition)`. Each run uploads the ISO and SHA-256 file as a temporary test artifact. Development builds do not create public GitHub Releases; a release is published only after manual review and approval.

## Live session

The live desktop signs in automatically as **pro**. The live-session password is **live**, and the live account has passwordless sudo for the live environment. The installed system's user and password are selected in the installer.

## Scope and verification

This engine creates a Debian-based live ISO with XFCE and a Calamares graphical installer. Automated checks inspect the ISO structure, boot records and SquashFS, followed by a QEMU BIOS boot test. UEFI and interactive installation testing are still required before calling a release fully tested.

Do not treat a successful ISO creation as proof that all hardware boots correctly. Test it in a virtual machine first, then on supported hardware.

## Project

- Main project: https://github.com/Abderrahmane-bidi/pro-linux
- Build system: https://github.com/Abderrahmane-bidi/PRO-LINUX-BUILD

## Graphical installer

The live desktop includes an **Install PRO LINUX** launcher powered by Calamares. The installer uses the Debian module sequence with a dedicated PRO LINUX branding directory. It provides language, keyboard, user and disk setup pages. Review the partition plan carefully and confirm before installation. The installer must pass BIOS/UEFI virtual-machine tests before a release is considered production-ready.


## PRO STORE

PRO LINUX includes **PRO STORE**, a lightweight GTK application manager available from the XFCE applications menu. It provides a searchable catalogue of selected Debian packages, category filters, installed-state detection, and install/remove actions through `pkexec` and APT. Package operations are limited to the built-in catalogue; the store does not execute arbitrary commands or install third-party scripts.

The initial catalogue includes Firefox ESR, VLC, LibreOffice Writer, GIMP, Audacity, Thunderbird, Transmission, and selected system utilities. An internet connection is required to install or remove applications.
