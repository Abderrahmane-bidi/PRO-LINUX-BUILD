# PRO Repository Format — Design Draft

**Status:** design proposal only. No production repository or trusted signing key exists yet.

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

Each package record should contain:
- `name`: lowercase package identifier
- `version`: package version
- `architecture`: `amd64`, `arm64`, or `all`
- `filename`: relative path below the repository package directory
- `size`: exact payload size in bytes
- `sha256`: lowercase SHA-256 digest of the complete payload
- `depends`: explicit dependency constraints
- `description` and `license`

The index itself should include a format version, repository identifier,
generation time, and monotonically increasing release sequence.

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

A checksum alone detects accidental or malicious payload changes only when the
expected checksum is already trusted. It does not authenticate an unsigned
index.

## 5. Current prototype boundary

The current PPM supports local catalog inspection and SHA-256 comparison for a
local file. It does not fetch repositories, verify signatures, install or
remove packages, execute package scripts, or replace APT/dpkg. The sample
catalog in this repository is not signed and is not a production source.

## 6. Release gate

Do not enable installation until signature verification, key provisioning and
rotation, rollback protection, dependency solving, atomic transactions,
unprivileged download handling, privileged-operation review, recovery, and
isolated integration tests have been implemented and independently reviewed.
