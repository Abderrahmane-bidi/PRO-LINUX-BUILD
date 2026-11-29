# PRO BUILD SYSTEM

Official build framework for **PRO LINUX**, a Debian-based live distribution.

**PRO LINUX — Power • Speed • Freedom**

## Build design

The build is split into numbered stages so each part can be maintained and diagnosed independently.

| Stage | Script | Responsibility |
|---|---|---|
| 01 | `scripts/01-prepare-host.sh` | Install host build dependencies |
| 02 | `scripts/02-packages.sh` | Define the desktop and application package set |
| 03 | `scripts/03-branding.sh` | Add PRO LINUX identity to the live system |
| 04 | `scripts/04-configure.sh` | Configure Debian Live |
| 05 | `scripts/05-build-iso.sh` | Build the live image |
| 06 | `scripts/06-collect-iso.sh` | Collect the generated ISO |
| 07 | `scripts/07-checksums.sh` | Generate SHA-256 checksums |
| 08 | `scripts/08-test-iso.sh` | Check the ISO and live filesystem |

## Requirements

- A Debian/Ubuntu-based build host or the GitHub Actions Ubuntu 24.04 runner
- Internet access
- Root privileges for package installation and image construction
- Sufficient free disk space for a full live-system build

## Build locally

From the repository root:

```bash
sudo bash build.sh
```

The orchestrator runs each stage in order and writes a timestamped log under `logs/`.

Generated images and checksums are placed in `output/`.

## Build with GitHub Actions

Open **Actions → PRO LINUX ISO Build → Run workflow**. A successful run uploads an artifact named `PRO-LINUX-ISO-<run number>`.

Pushes to `main` also trigger the workflow when project files change.

## Important notes

- This is the initial modular build-system foundation. The first successful CI run is required before calling the ISO pipeline verified.
- The package selection and Debian Live configuration will be refined after reviewing the build logs and testing the resulting ISO in a virtual machine.
- The build does not partition or install to a physical disk.
- Do not delete previous build output until you have backed up anything you need.

## Project

- Main project: https://github.com/Abderrahmane-bidi/pro-linux
- Build system: https://github.com/Abderrahmane-bidi/PRO-LINUX-BUILD
