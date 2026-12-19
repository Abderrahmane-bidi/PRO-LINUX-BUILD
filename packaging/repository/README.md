# PRO APT Repository — implementation plan

This directory documents the repository design. **It is not a live package repository yet.** Do not add this source to users' APT configuration until signed metadata and published packages exist.

## Target layout
The intended distribution is Debian Trixie, component `main`, architecture `amd64` (and `all` for architecture-independent packages):

```text
dists/trixie/InRelease
dists/trixie/Release
dists/trixie/Release.gpg
dists/trixie/main/binary-amd64/Packages.gz
pool/main/<package>/<package>_<version>_amd64.deb
```

## Release requirements
1. Build packages from reviewed source and record exact source commit and build environment.
2. Validate package metadata, dependencies, architecture and file contents.
3. Generate repository indexes with apt-ftparchive or an equivalent maintained tool.
4. Sign Release metadata using a dedicated offline/protected GPG signing key.
5. Publish the public key separately and document its full fingerprint.
6. Configure clients with a dedicated keyring and `signed-by=` option.
7. Test install, upgrade, removal and signature failure on clean Debian Trixie VMs.
8. Keep Debian security repositories enabled and never replace Debian packages without a documented reason.

## Key management
Never commit a private signing key or passphrase. Use protected CI secrets only for controlled signing, preferably with an offline release-signing process. Rotate and revoke keys with a documented recovery plan.

## Current status
- [x] First PRO .deb package source added and integrated into the ISO build; CI builds and inspects it.\n- [ ] Package QA and reproducible-build comparison completed.
- [x] Basic package build and content checks automated in GitHub Actions.\n- [ ] Full dependency and clean-install/upgrade QA completed.
- [ ] Repository metadata generation tested.
- [ ] Public signing key and fingerprint published.
- [ ] Signed repository hosted over HTTPS.
- [ ] Clean-client install/upgrade tests passed.

Until every release requirement is complete, distribute development packages only as clearly labelled test artifacts. Do not claim this repository is operational.
