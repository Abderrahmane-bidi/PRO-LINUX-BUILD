# PRO Repository Format — Design Draft

**Status:** experimental design only. No production repository or trusted signing key exists yet.

## 1. Repository layout

A future hosted repository should use immutable package files and a small metadata
index, for example:

```text
pro-repository/
  metadata/
    index.json
    index.json.minisig
  packages/
    pro-store/0.1.0/pro-store-0.1.0-all.pro
```

Package filenames and versions must be immutable. Publishing a changed payload
requires a new version and a new digest.

## 2. Index fields

The draft index uses `format: 1`, a repository identifier, an optional monotonic
`sequence`, an optional ISO-8601 `generated_at` timestamp, and a `packages` list.
Each package record supports:
- `name`: lowercase package identifier
- `version`: non-empty package version
- `architecture`: `amd64`, `arm64`, or `all`
- `filename`: safe relative POSIX path below the repository package directory
- `size`: exact positive payload size in bytes
- `sha256`: lowercase SHA-256 digest of the complete payload
- `depends`: list of non-empty dependency declarations
- `description` and `license`

The JSON Schema is at `pro-packages/pro-package-index.schema.json`.
The PPM validator additionally rejects absolute paths, parent-directory
segments, backslashes, duplicate package names, invalid sizes, and malformed
digests. When `filename` is supplied, both `size` and a non-null `sha256`
are mandatory.

## 3. Signature and trust model

The eventual production design should sign the exact index bytes with a
well-reviewed Ed25519-based signing tool (for example, minisign). Clients must
ship or securely provision a trusted public key independently of the
downloadable repository. A public key downloaded beside an index must never
be trusted automatically.

Key rotation must require authorization by an already trusted key or a
separately documented recovery process. Private signing keys must never be
committed to this repository, CI logs, or package files.

## 4. Client verification order

A future client must:
1. Obtain the index and detached signature over authenticated transport.
2. Verify the signature against a locally trusted public key.
3. Reject unsupported formats, invalid fields, duplicate package names,
   expired metadata, and release-sequence rollback.
4. Download a selected immutable payload only after metadata is trusted.
5. Check exact file size and SHA-256 before any installation action.
6. Install only after a separately reviewed transaction, dependency, rollback,
   and privilege model is implemented.

A checksum alone detects payload changes only when the expected checksum is
already trusted. It does not authenticate an unsigned index.

## 5. Current prototype boundary

The current PPM supports local catalog inspection, structural validation,
SHA-256 comparison for a local file, and detached minisign verification using
a public key supplied independently by the operator. It does not fetch
repositories, install or remove packages, execute package scripts, or replace
APT/dpkg. The sample catalog is not signed and is not a production source.

## 6. Release gate

Do not enable installation until signature verification, key provisioning and
rotation, rollback protection, dependency solving, atomic transactions,
unprivileged download handling, privileged-operation review, recovery, and
isolated integration tests have been implemented and independently reviewed.


## 7. Implemented local signature-verification command

The PPM prototype now offers an end-to-end local check:

```sh
python3 tools/ppm.py verify-signed-repository ./pro-repository \
  --public-key /path/to/independently-trusted.pub
```

By default it checks the detached signature at
`metadata/index.json.minisig` against the supplied trusted public key, and
only then runs the repository structure, package identity, size, and digest
checks. A non-zero signature result stops processing. The public key must be
provisioned through a trusted channel; never take it from the repository being
checked. The command does not fetch, install, or execute packages.

The test suite uses a fake `minisign` executable to exercise success and
failure control flow. This validates the integration logic, **not** the
cryptographic implementation itself. A release candidate still requires
real minisign integration tests with an independently generated test keypair,
plus documented key custody and rotation procedures. The current sample
repository remains unsigned; no production signing key is present.


## 8. Optional local anti-rollback state in PPM

For a signed local repository, an operator may additionally supply a state file:

```sh
python3 tools/ppm.py verify-signed-repository ./pro-repository \
  --public-key /path/to/independently-trusted.pub \
  --state-file ~/.local/state/pro-linux/pro-repository-trust.json
```

After signature and repository-content verification, PPM checks that the index
sequence is strictly greater than the last sequence recorded for that exact
repository identifier. It then atomically replaces the state file. Replays,
equal sequences, lower sequences, malformed state, and state belonging to a
different repository are rejected. Without `--state-file`, signature and
integrity verification still work but rollback protection is explicitly
reported as disabled.

This is a local prototype, not a complete anti-rollback guarantee: deleting,
restoring, or editing the state file can reset the remembered sequence. The
state file must be kept in a user-controlled, access-protected location and
backed up securely. A production client needs protected monotonic storage or
an authenticated transparency/checkpoint service, plus recovery and device
migration procedures. Sequence numbers are only meaningful when bound to the
signed index and a trusted repository identity.
