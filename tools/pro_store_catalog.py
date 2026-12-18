#!/usr/bin/env python3
"""Read-only PRO STORE view of a local repository index.

This command validates repository contents and reports signature trust honestly.
It never downloads, installs, removes, or executes packages.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

from ppm import verify_signature
from pro_repo_verify import verify_repository


def load_store_view(repository: Path, architecture: str | None = None,
                    public_key: Path | None = None) -> dict:
    repository = Path(repository)
    verification = verify_repository(repository, architecture)
    index_path = repository / "metadata" / "index.json"
    signature_path = repository / "metadata" / "index.json.minisig"

    if public_key is not None:
        if not signature_path.is_file() or signature_path.is_symlink():
            raise ValueError("a trusted public key was supplied but repository signature is missing")
        ok, detail = verify_signature(index_path, signature_path, public_key)
        if not ok:
            raise ValueError(f"repository signature verification failed: {detail}")
        signature_status = "verified"
    elif signature_path.exists():
        if signature_path.is_symlink() or not signature_path.is_file():
            raise ValueError("signature path is not a regular file")
        signature_status = "present_unverified"
    else:
        signature_status = "unsigned"

    index = json.loads(index_path.read_text(encoding="utf-8"))
    packages = []
    for item in index["packages"]:
        if architecture is not None and item["architecture"] not in {"all", architecture}:
            continue
        packages.append({
            "name": item["name"],
            "version": item["version"],
            "architecture": item["architecture"],
            "size": item["size"],
            "sha256": item["sha256"],
            "signature_status": signature_status,
            "install_available": False,
        })
    return {
        "store": "PRO STORE",
        "repository": verification["repository"],
        "sequence": verification["sequence"],
        "target_architecture": architecture,
        "repository_integrity": "verified",
        "signature_status": signature_status,
        "install_enabled": False,
        "packages": packages,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Show a read-only PRO STORE catalog from a local repository"
    )
    parser.add_argument("repository", type=Path)
    parser.add_argument("--architecture", choices=("amd64", "arm64"))
    parser.add_argument("--public-key", type=Path,
                        help="independently trusted public key; verifies index signature")
    args = parser.parse_args()
    try:
        result = load_store_view(args.repository, args.architecture, args.public_key)
    except (OSError, ValueError) as exc:
        print(f"pro-store: error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
