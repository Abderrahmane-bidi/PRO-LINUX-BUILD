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
| 04 | scripts/04-customize-rootfs.sh | Configure the PRO LINUX identity, live account, LightDM and installer integration |
| 05 | scripts/05-build-filesystem.sh | Prepare kernel/initramfs and generate compressed SquashFS |
| 06 | scripts/06-prepare-boot.sh | Write GRUB boot entries |
| 07 | scripts/07-build-iso.sh | Create the bootable ISO using grub-mkrescue |
| 08 | scripts/08-verify-iso.sh | Verify live files, BIOS/UEFI boot records, SquashFS and checksum |
| 09 | scripts/09-test-boot.sh | Boot the generated ISO in QEMU and check that it reaches a login prompt (BIOS mode) |

Stages 01–08 run through **build.sh**. Stage 09 is run separately by GitHub Actions after the ISO has been built, or can be run locally when QEMU is installed.

## Build locally

On a Debian/Ubuntu AMD64 host with internet access and sufficient free disk space:

**sudo bash build.sh**

To run the BIOS QEMU boot test after a successful build:

**sudo bash scripts/09-test-boot.sh**

Generated files:
- output/PRO-LINUX-1.0-trixie-amd64.iso
- output/PRO-LINUX-1.0-trixie-amd64.iso.sha256
- Timestamped logs in logs/

## GitHub Actions

Open **Actions → PRO LINUX Trixie ISO Build → Run workflow**. The workflow uploads the ISO and SHA-256 file as an artifact after a successful build. Pushes to main also trigger a build when project files change. The workflow then runs the QEMU BIOS boot test and publishes a GitHub Release only if the build and test steps succeed.

## Live session

The initial live-session account is **pro** with password **live**. This is a known default credential for the live image; replace it with a safer release-specific arrangement before publishing a public image. The live account has passwordless sudo for the live environment.

## Scope and verification

This engine creates a Debian-based live ISO and includes a **Calamares graphical-installer integration** when the Calamares configuration is present in the root filesystem. The build script configures the installer launcher and partitioning defaults, but the presence of the launcher does not by itself prove that installation is fully tested.

The automated ISO checks inspect the live filesystem, boot records, SquashFS and checksum. GitHub Actions also performs a QEMU BIOS boot test and checks whether the live system reaches a login prompt. A corresponding interactive UEFI virtual-machine test is not currently part of that workflow.

Do not treat a successful ISO creation or a BIOS-only QEMU test as proof that every firmware mode or hardware configuration works. Test the installer in disposable BIOS and UEFI virtual machines before considering a release production-ready, then test supported physical hardware.

## Project

- Main project: https://github.com/Abderrahmane-bidi/pro-linux
- Build system: https://github.com/Abderrahmane-bidi/PRO-LINUX-BUILD

## Graphical installer

The live desktop includes an **Install PRO LINUX** launcher powered by Calamares when the Calamares settings file is available during the build. The installer is configured with language, keyboard, user and disk setup pages from the installed Calamares module sequence. Disk changes must be reviewed carefully before confirmation. Verify the complete installation flow in disposable BIOS and UEFI virtual machines before describing the installer as production-ready.
