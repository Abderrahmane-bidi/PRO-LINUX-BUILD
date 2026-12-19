# PRO LINUX User Guide

**PRO LINUX — Power • Speed • Freedom**

## About
PRO LINUX is based on Debian GNU/Linux 13 (Trixie), targets AMD64 and uses the XFCE desktop. The build framework and maintained source files are available in this repository.

## Before installation
1. Download ISO images only from the official Releases page.
2. Verify the accompanying SHA-256 checksum.
3. Test the live image in a virtual machine or live session first.
4. Back up important files.
5. Review disk partitioning carefully; selecting the wrong disk can cause data loss.

## Updating
After connecting to the internet, refresh package indexes and install updates from the trusted repositories configured on the system:

```bash
sudo apt update
sudo apt full-upgrade
```

Do not add unknown repositories or disable APT signature verification.

## Reporting a problem
Open an Issue in the build repository. Include the release, device details, reproduction steps, expected and actual results. Remove passwords, tokens and personal information from logs before sharing them.

## Current support limits
A successful ISO build does not guarantee compatibility with every device. BIOS, UEFI, installer and real-hardware testing are required before a release can be described as stable. See README.md and SECURITY.md for support scope and security policy.
