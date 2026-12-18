#!/usr/bin/env python3
"""Create a detached signature for a local PRO repository index.

The private key is supplied by the operator and is never copied or uploaded.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def sign_repository_index(
    repository: Path, secret_key: Path, public_key: Path,
    signature_path: Path | None = None, minisign: str | None = None,
) -> Path:
    repository = Path(repository)
    metadata = repository / "metadata"
    index = metadata / "index.json"
    secret_key = Path(secret_key)
    public_key = Path(public_key)
    signature = signature_path or (metadata / "index.json.minisig")

    for label, path in (
        ("repository", repository), ("metadata directory", metadata),
        ("index", index), ("secret key", secret_key), ("public key", public_key),
    ):
        if path.is_symlink() or not (path.is_dir() if label in {"repository", "metadata directory"} else path.is_file()):
            raise ValueError(f"{label} must be an existing regular non-symlink path: {path}")
    if signature.exists() or signature.is_symlink():
        raise ValueError(f"refusing to overwrite existing signature: {signature}")
    if signature.parent.resolve() != metadata.resolve():
        raise ValueError("signature must be written inside the repository metadata directory")

    executable = minisign or shutil.which("minisign")
    if not executable:
        raise ValueError("minisign is not installed; install it from a trusted OS repository")

    fd, temporary = tempfile.mkstemp(prefix=".index-signature-", dir=metadata)
    os.close(fd)
    os.unlink(temporary)
    temp_path = Path(temporary)
    try:
        # Do not capture stdin/stdout: minisign may need to prompt for the key passphrase.
        signed = subprocess.run(
            [executable, "-S", "-s", str(secret_key), "-m", str(index), "-x", str(temp_path)],
            check=False,
        )
        if signed.returncode != 0 or not temp_path.is_file() or temp_path.is_symlink():
            raise ValueError("minisign failed to create a detached signature")
        verified = subprocess.run(
            [executable, "-Vm", str(index), "-x", str(temp_path), "-p", str(public_key)],
            check=False,
        )
        if verified.returncode != 0:
            raise ValueError("signature did not verify with the supplied public key; output was not published")
        os.replace(temp_path, signature)
        return signature
    finally:
        try:
            temp_path.unlink()
        except FileNotFoundError:
            pass


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sign a local PRO repository index; no publishing or package installation"
    )
    parser.add_argument("repository", type=Path)
    parser.add_argument("--secret-key", required=True, type=Path,
                        help="operator-held minisign private key (never uploaded)")
    parser.add_argument("--public-key", required=True, type=Path,
                        help="matching public key used to verify the newly created signature")
    args = parser.parse_args()
    try:
        signature = sign_repository_index(args.repository, args.secret_key, args.public_key)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Signature created and locally verified: {signature}")
    print("Keep the private key offline; distribute the public key through an independent trusted channel.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
