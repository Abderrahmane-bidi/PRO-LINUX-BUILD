# PRO BUILD SYSTEM

Official build framework for **PRO LINUX**.

**PRO LINUX — Power • Speed • Freedom**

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
- output/PRO-LINUX-1.0-trixie-amd64.iso
- output/PRO-LINUX-1.0-trixie-amd64.iso.sha256
- Timestamped logs in logs/

## GitHub Actions

Open **Actions → PRO LINUX Trixie ISO Build → Run workflow**. The workflow uploads the ISO and SHA-256 file as an artifact after a successful build. Pushes to main also trigger a build when project files change.

## Live session

The initial live-session account is **pro** with password **live**. Change this before publishing a public image. The live account has passwordless sudo for the live environment.

## Scope and verification

This engine creates a Debian-based live ISO. It does **not** yet include a disk installer or a graphical installer such as Calamares. The current automated checks inspect the ISO structure, boot records and SquashFS; a full interactive BIOS/UEFI boot test in a virtual machine is still required before calling a release fully tested.

Do not treat a successful ISO creation as proof that all hardware boots correctly. Test it in a virtual machine first, then on supported hardware.

## Project

- Main project: https://github.com/Abderrahmane-bidi/pro-linux
- Build system: https://github.com/Abderrahmane-bidi/PRO-LINUX-BUILD


## Wine Edition (separate build branch)

The `wine-edition` branch builds a second ISO independently of the standard edition:

- ISO: `PRO-LINUX-Wine-1.0-trixie-amd64.iso`
- Includes Wine, 64-bit and 32-bit compatibility libraries, Winetricks and supporting tools.
- The live desktop includes a **Wine Configuration** launcher.
- Windows application compatibility varies; not every `.exe` program or game will work.

To build this edition, open **Actions → PRO LINUX Trixie ISO Build**, select the `wine-edition` branch, then run the workflow. Successful builds publish a release with a `wine-v1.0.*` tag. The `main` branch and its standard ISO configuration remain separate.
