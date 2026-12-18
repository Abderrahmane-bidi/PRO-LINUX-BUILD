# PRO Packages and Package Manager

**Status:** experimental, metadata-only prototype.

The PRO package ecosystem currently has:
- a sample JSON catalog at `catalog.json`
- a Python command-line prototype at `../tools/ppm.py`

## Try PPM

Requires Python 3.10+; no third-party dependencies.

```sh
python3 tools/ppm.py verify
python3 tools/ppm.py list
python3 tools/ppm.py info pro-store
```

By default PPM reads `pro-packages/catalog.json`. Use `--catalog PATH` to select
another catalog.

## Current limitations

PPM only reads and validates package metadata. It does **not** install, remove,
upgrade, download, or execute software. The catalog is unsigned example data,
not a production repository. It does not replace Debian APT/dpkg.

Before installation support, PRO needs signed repository metadata, key
management and rotation, authenticated transport, dependency/conflict
resolution, payload verification, rollback, audit logging, and extensive
isolated testing. Existing PRO LINUX releases continue using Debian APT/dpkg.
