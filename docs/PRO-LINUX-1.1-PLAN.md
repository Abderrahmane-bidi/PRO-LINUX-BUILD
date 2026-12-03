# PRO LINUX 1.1 — Development plan

**Status:** In development. This is not a published ISO.

## Goals
- Replace inherited installer branding with PRO LINUX 1.1 branding.
- Keep the Debian 13 Trixie AMD64 base and XFCE desktop.
- Review the live desktop identity, launcher labels, and system release information.
- Improve the installer presentation while preserving its existing installation workflow.
- Run build, ISO structure, checksum, and virtual-machine boot checks before publishing.

## Validation gates
1. Confirm the Calamares configuration loads the dedicated `pro-linux` branding directory.
2. Build the ISO successfully in GitHub Actions.
3. Verify the ISO filesystem, BIOS/UEFI boot files, and SHA-256 checksum.
4. Test the installer flow in a virtual machine without committing disk changes.
5. Only after all checks pass, publish a v1.1 release and update the website download link.

The current public 1.0 release remains the download target until these checks are complete.
