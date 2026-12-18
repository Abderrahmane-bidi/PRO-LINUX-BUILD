# PRO Packages and Package Manager

**Status:** experimental, metadata-only prototype.

The PRO package ecosystem currently has:
- a sample JSON catalog at `catalog.json`
- a Python command-line prototype at `../tools/ppm.py`
- a proposed repository and signature design at `../docs/PRO-REPOSITORY-FORMAT.md`

## Try PPM

Requires Python 3.10+; no third-party dependencies.

```sh
python3 tools/ppm.py verify
python3 tools/ppm.py list
python3 tools/ppm.py info pro-store
python3 tools/ppm.py verify-file pro-store /path/to/local-package.pro
```

By default PPM reads `pro-packages/catalog.json`. Use `--catalog PATH` to select
another catalog. The `verify-file` command requires a real 64-character SHA-256
digest in the selected catalog; the example package entries intentionally have
no payload digest yet.

## Current limitations

PPM only reads metadata and compares hashes of local files. It does **not**
install, remove, upgrade, download, or execute software. The catalog is unsigned
example data, not a production repository. A checksum from an unsigned catalog
does not authenticate a package. PPM does not replace Debian APT/dpkg.

Installation remains disabled until signed metadata, trusted key provisioning
and rotation, rollback protection, dependency/conflict resolution, payload
verification, transactional installation, recovery, audit logging, and
extensive isolated testing are complete. Existing PRO LINUX releases continue
using Debian APT/dpkg.
