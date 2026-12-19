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

This engine creates a Debian-based live ISO. The live desktop is documented as including a Calamares installer launcher. Treat installation as experimental until the installer completes end-to-end tests on both BIOS and UEFI virtual machines and supported physical hardware. The automated checks inspect ISO structure, boot records and SquashFS; they do not prove that every installation scenario works.

Do not treat a successful ISO creation as proof that all hardware boots correctly. Test it in a virtual machine first, then on supported hardware.

## Project

- Main project: https://github.com/Abderrahmane-bidi/pro-linux
- Build system: https://github.com/Abderrahmane-bidi/PRO-LINUX-BUILD

## Graphical installer

The live desktop includes a **Install PRO LINUX** launcher powered by Calamares. The installer provides language, keyboard, user and disk setup pages. Disk changes are not preselected; review the partition plan carefully and confirm before installation. The installer must pass BIOS/UEFI virtual-machine tests before a release is considered production-ready.


## Community and contribution

- Contribution guide: [CONTRIBUTING.md](CONTRIBUTING.md)
- Community standards: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- Security reporting and update policy: [SECURITY.md](SECURITY.md)
- Arabic user guide: [docs/ar/README.md](docs/ar/README.md)
- English user guide: [docs/en/README.md](docs/en/README.md)
- PRO APT repository design and readiness checklist: [packaging/repository/README.md](packaging/repository/README.md)

Use GitHub Issues to report bugs and request features. GitHub Discussions should be enabled in the repository settings by a maintainer before it is advertised as an active forum.

## Automated quality checks

The `PRO LINUX quality checks` workflow validates shell syntax, compiles Python sources and checks that core project documentation exists on pushes and pull requests. These checks complement, but do not replace, ISO boot, installer, hardware and security testing.

## Repository status — important

The PRO APT repository is currently a documented implementation plan, not a published or signed APT service. No private signing key is stored in this repository. Do not configure user systems to install packages from a PRO repository until signed metadata, a published key fingerprint and clean-client installation tests are available.

The live-session account configured by the current build is intended for testing. Review and change the live-session credentials and sudo policy before distributing a production image.
