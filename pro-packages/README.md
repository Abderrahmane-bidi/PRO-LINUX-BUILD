# PRO Packages and Package Manager

**Status:** experimental prototype. Package installation is not implemented.

## Try PPM

Requires Python 3.10+ for catalog and file checks. Signature verification also
requires the `minisign` command installed from a trusted operating-system source.

```sh
python3 tools/ppm.py verify
python3 tools/ppm.py list
python3 tools/ppm.py info pro-store
python3 tools/ppm.py verify-file pro-store /path/to/local-package.pro
python3 tools/ppm.py verify-signature index.json index.json.minisig --public-key /etc/pro-linux/repository.pub
```

The public key path above is an example. The trusted public key must be
provisioned independently and authenticated; never trust a key merely because
it was downloaded beside the repository index.

By default PPM reads `pro-packages/catalog.json`. Use `--catalog PATH` to select
another catalog. The sample package entries intentionally have no payload
digest, so `verify-file` will refuse to claim they are verified.

## Security boundaries

- `verify-signature` delegates detached signature verification to minisign
  using the explicitly supplied local public-key file.
- `verify-file` compares a local payload's SHA-256 with catalog metadata.
- Neither command downloads or installs software.
- A hash in an unsigned catalog is not an authenticity guarantee.
- Signature verification alone does not provide rollback protection or solve
  dependency, transaction, privilege, or recovery risks.

The sample catalog is unsigned example data, not a production repository.
PPM does **not** install, remove, upgrade, download, or execute software and
does not replace Debian APT/dpkg. Existing PRO LINUX releases continue using
APT/dpkg until a complete, reviewed replacement is ready.


## Build a prototype .pro archive

The experimental builder creates a deterministic ZIP-based `.pro` container.
It stores a JSON manifest and regular payload files under `payload/`. It rejects
symbolic links, empty source directories, and output paths inside the source.
It does not execute scripts, install files, or grant privileges.

```sh
python3 tools/pro_pack.py ./my-app ./dist/my-app-1.0.0-all.pro \
  --name my-app --version 1.0.0 --architecture all \
  --description "Example PRO application" --license MIT
```

The builder prints the archive size and SHA-256 digest. This is a prototype
container format, not yet a production package/install format. Do not install
or execute its contents. Tests live in `tests/test_pro_pack.py`.


## Verify a built .pro archive

Use the read-only verifier before considering a package for review:

```sh
python3 tools/pro_verify.py ./dist/my-app-1.0.0-all.pro
```

The verifier checks the archive structure, manifest fields, duplicate and unsafe
paths, symbolic links, a 512 MiB uncompressed-size ceiling, and each payload
file's declared size and SHA-256. It does not extract files or execute package
content. A successful result proves internal consistency only; it does not
prove publisher identity or package safety. Authenticity still requires a
separately trusted signature and key-management process.

Run all packaging and PPM tests with:

```sh
python3 -m unittest discover -s tests -v
```


## Check a package against the catalog

After building a local archive, add its exact byte size and SHA-256 to the
catalog entry, then run:

```sh
python3 tools/ppm.py --catalog pro-packages/catalog.json verify-package pro-store ./dist/pro-store-0.1.0-all.pro
```

This checks the archive manifest and payload digests, then compares package
name, version, architecture, and any catalog size/digest fields. It remains a
read-only integrity check: it does not authenticate an unsigned catalog and
does not install or execute the package.


## Build an unsigned local repository staging tree

Place verified `.pro` archives in one input directory, then run:

```sh
python3 tools/pro_repo.py ./dist/packages ./dist/pro-repository --repository "PRO Experimental" --sequence 1
```

The tool verifies each archive, rejects duplicate package names, copies the
immutable package files into a repository layout, and writes
`metadata/index.json` with exact sizes and SHA-256 digests. The output directory
must not already exist. This is local staging only: it does not upload, publish,
sign, install, or execute anything. The generated index is unsigned and must
not be treated as a trusted production repository.


## Verify a staged repository locally

After creating the staging tree, run the read-only repository verifier:

```sh
python3 tools/pro_repo_verify.py ./dist/pro-repository
```

It checks the index structure, safe package paths, required sizes and SHA-256
digests, and each archive's internal manifest identity. It does not install or
execute packages. A successful check establishes local consistency only: the
index remains unsigned and is not authenticated as publisher-approved.


### One-command PPM repository check

The PPM prototype also exposes the repository verifier directly:

```sh
python3 tools/ppm.py verify-repository ./dist/pro-repository
```

This is an integrity/consistency check only. The output explicitly reports
`"signed": false` because no trusted publisher signature is being asserted.
Use `verify-signature` with a public key provisioned independently when
checking a detached minisign signature; never trust a key fetched beside the
index automatically.


### Verify a signed repository and optionally reject rollback

The local PPM command checks the detached signature before checking repository
contents. The public key must be trusted and provisioned independently:

```sh
python3 tools/ppm.py verify-signed-repository ./dist/pro-repository \
  --public-key /path/to/trusted-repository.pub
```

To remember the highest accepted sequence on this device, add a local state
file path:

```sh
python3 tools/ppm.py verify-signed-repository ./dist/pro-repository \
  --public-key /path/to/trusted-repository.pub \
  --state-file ~/.local/state/pro-linux/repository-trust.json
```

When enabled, PPM accepts only a strictly newer sequence for the same
repository identifier and atomically updates the state file after successful
signature and content verification. Without this option, rollback protection
is off. Protect the state file: deleting or restoring an older copy resets
the local remembered sequence. This prototype does not provide hardware-backed
monotonic storage or a remote transparency service. It remains verification
only; it does not install or execute packages.


### Sign a local repository index (operator-controlled)

After reviewing a staged repository, an operator who already controls a
minisign private key may create a detached signature locally:

```sh
python3 tools/pro_repo_sign.py ./dist/pro-repository \
  --secret-key /secure/offline/path/repository.key \
  --public-key /path/to/matching-trusted.pub
```

The command asks minisign to use the supplied private key, verifies the
resulting signature against the supplied public key, and only then places
`metadata/index.json.minisig` in the staging tree. It refuses to overwrite an
existing signature. The private key is never copied into the repository,
printed, uploaded, or stored by this tool. Keep it offline and protect it
with an appropriate passphrase and backups. The public key still must be
distributed and trusted independently by clients. This tool signs only the
index; it does not publish the repository, sign individual packages, or
install software.


### Check repository architecture compatibility

A repository can be checked for a target architecture without installing
anything. Universal packages (`all`) are accepted for either target;
architecture-specific packages must match exactly:

```sh
python3 tools/ppm.py verify-repository ./dist/pro-repository --architecture amd64
python3 tools/ppm.py verify-signed-repository ./dist/pro-repository \
  --public-key /path/to/trusted.pub --architecture arm64
```

The supported targets in this prototype are `amd64` and `arm64`. This check
validates the package metadata and archive identity; it does not emulate or
prove runtime compatibility on the target hardware.
