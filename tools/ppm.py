#!/usr/bin/env python3
"""PRO Package Manager prototype: inspect metadata and verify local integrity.

No package installation, removal, download, or payload execution is supported.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from pro_verify import verify_package
from pro_repo_verify import verify_repository

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9+.-]{0,63}$")
ARCHES = {"amd64", "arm64", "all"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _valid_relative_filename(value: object) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    return (
        not path.is_absolute()
        and value not in {".", ".."}
        and all(part not in {"", ".", ".."} for part in path.parts)
    )


def load_catalog(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read catalog: {exc}") from exc
    if not isinstance(data, dict) or data.get("format") != 1:
        raise ValueError("unsupported catalog format (expected format: 1)")
    packages = data.get("packages")
    if not isinstance(packages, list):
        raise ValueError("catalog 'packages' must be a list")
    sequence = data.get("sequence")
    if sequence is not None and (
        not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 1
    ):
        raise ValueError("catalog 'sequence' must be a positive integer")
    repository = data.get("repository")
    if repository is not None and (
        not isinstance(repository, str) or not repository.strip()
    ):
        raise ValueError("catalog 'repository' must be a non-empty string")

    seen = set()
    for item in packages:
        if not isinstance(item, dict):
            raise ValueError("each package entry must be an object")
        name = item.get("name")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name):
            raise ValueError(f"invalid package name: {name!r}")
        if name in seen:
            raise ValueError(f"duplicate package: {name}")
        seen.add(name)
        if not isinstance(item.get("version"), str) or not item["version"].strip():
            raise ValueError(f"{name}: missing version")
        if item.get("architecture") not in ARCHES:
            raise ValueError(f"{name}: unsupported architecture")

        digest = item.get("sha256")
        if digest is not None and (
            not isinstance(digest, str) or not SHA256_RE.fullmatch(digest)
        ):
            raise ValueError(f"{name}: sha256 must be 64 lowercase hex characters")

        if "filename" in item and not _valid_relative_filename(item["filename"]):
            raise ValueError(f"{name}: filename must be a safe relative POSIX path")
        if "size" in item and (
            not isinstance(item["size"], int)
            or isinstance(item["size"], bool)
            or item["size"] <= 0
        ):
            raise ValueError(f"{name}: size must be a positive integer")
        if "filename" in item and ("size" not in item or digest is None):
            raise ValueError(f"{name}: filename requires size and sha256")
        if "depends" in item and (
            not isinstance(item["depends"], list)
            or any(not isinstance(dep, str) or not dep.strip()
                   for dep in item["depends"])
        ):
            raise ValueError(f"{name}: depends must be a list of non-empty strings")
        for field in ("description", "license"):
            if field in item and not isinstance(item[field], str):
                raise ValueError(f"{name}: {field} must be a string")
    return data


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_signature(index: Path, signature: Path, public_key: Path) -> tuple[bool, str]:
    """Verify detached minisign signature against a locally trusted public key file."""
    for label, path in (("index", index), ("signature", signature), ("public key", public_key)):
        if path.is_symlink() or not path.is_file():
            return False, f"{label} file does not exist or is not a regular non-symlink file: {path}"
    executable = shutil.which("minisign")
    if executable is None:
        return False, "minisign is not installed; install it from your trusted OS repository"
    try:
        result = subprocess.run(
            [executable, "-Vm", str(index), "-x", str(signature), "-p", str(public_key)],
            capture_output=True, text=True, check=False, timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"could not run minisign: {exc}"
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        return False, detail or "signature verification failed"
    return True, (result.stdout or "Signature verified.").strip()



def check_and_update_trusted_sequence(state_path: Path, repository: str, sequence: int) -> tuple[bool, str]:
    """Compare against caller-managed local trust state, then atomically advance it."""
    state_path = Path(state_path)
    if state_path.is_symlink():
        return False, "trusted state file must not be a symlink"
    if not state_path.parent.is_dir():
        return False, "trusted state parent directory does not exist"
    if state_path.exists() and not state_path.is_file():
        return False, "trusted state path is not a regular file"
    if state_path.exists():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            return False, f"cannot read trusted state: {exc}"
        if not isinstance(state, dict) or state.get("format") != 1:
            return False, "unsupported trusted state format"
        if state.get("repository") != repository:
            return False, "trusted state belongs to a different repository"
        previous = state.get("sequence")
        if not isinstance(previous, int) or isinstance(previous, bool) or previous < 1:
            return False, "trusted state sequence is invalid"
        if sequence <= previous:
            return False, f"rollback or replay rejected: sequence {sequence} is not newer than trusted sequence {previous}"

    payload = json.dumps(
        {"format": 1, "repository": repository, "sequence": sequence},
        sort_keys=True, separators=(",", ":"),
    ) + "\\n"
    temporary_name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=state_path.parent,
            prefix=f".{state_path.name}.", delete=False,
        ) as stream:
            temporary_name = stream.name
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_name, state_path)
        temporary_name = None
    except OSError as exc:
        return False, f"cannot safely update trusted state: {exc}"
    finally:
        if temporary_name is not None:
            try:
                os.unlink(temporary_name)
            except OSError:
                pass
    return True, "trusted sequence advanced"

def main() -> int:
    parser = argparse.ArgumentParser(
        prog="ppm", description="PRO Package Manager — safe metadata prototype"
    )
    parser.add_argument(
        "--catalog", default="pro-packages/catalog.json",
        help="path to package catalog"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="list packages in the catalog")
    info = sub.add_parser("info", help="show package metadata")
    info.add_argument("name")
    sub.add_parser("verify", help="validate catalog metadata")
    repository_check = sub.add_parser(
        "verify-repository", help="verify a local staged repository (unsigned; integrity only)"
    )
    repository_check.add_argument("path", type=Path)
    check = sub.add_parser(
        "verify-file", help="compare a local file's SHA-256 with catalog metadata"
    )
    check.add_argument("name")
    check.add_argument("path", type=Path)
    package_check = sub.add_parser(
        "verify-package", help="verify a local .pro archive against catalog metadata"
    )
    package_check.add_argument("name")
    package_check.add_argument("path", type=Path)
    signature = sub.add_parser(
        "verify-signature", help="verify a detached minisign signature using a trusted local public key"
    )
    signature.add_argument("index", type=Path)
    signature.add_argument("signature", type=Path)
    signature.add_argument("--public-key", required=True, type=Path,
                           help="trusted public key file provisioned independently")
    signed_repository = sub.add_parser(
        "verify-signed-repository",
        help="verify repository index signature with a trusted local public key, then verify repository contents",
    )
    signed_repository.add_argument("path", type=Path, help="local repository directory")
    signed_repository.add_argument("--signature", type=Path,
                                   help="detached signature (default: PATH/metadata/index.json.minisig)")
    signed_repository.add_argument("--public-key", required=True, type=Path,
                                   help="trusted public key provisioned independently")
    signed_repository.add_argument("--state-file", type=Path,
                                   help="optional caller-managed local anti-rollback state file")

    args = parser.parse_args()

    if args.command == "verify-signed-repository":
        root = args.path
        index_path = root / "metadata" / "index.json"
        signature_path = args.signature or (root / "metadata" / "index.json.minisig")
        ok, message = verify_signature(index_path, signature_path, args.public_key)
        if not ok:
            print(f"ppm: signature verification failed: {message}", file=sys.stderr)
            return 2
        try:
            result = verify_repository(root)
        except (OSError, ValueError) as exc:
            print(f"ppm: repository verification failed after signature check: {exc}", file=sys.stderr)
            return 2
        result["signed"] = True
        result["signature"] = "verified with independently supplied public key"
        result["rollback_protection"] = False
        if args.state_file is not None:
            ok, state_message = check_and_update_trusted_sequence(
                args.state_file, result["repository"], result["sequence"]
            )
            if not ok:
                print(f"ppm: anti-rollback check failed: {state_message}", file=sys.stderr)
                return 2
            result["rollback_protection"] = True
            result["trusted_state"] = state_message
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "verify-repository":
        try:
            result = verify_repository(args.path)
        except (OSError, ValueError) as exc:
            print(f"ppm: repository verification failed: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "verify-signature":
        ok, message = verify_signature(args.index, args.signature, args.public_key)
        print(message, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 2

    try:
        catalog = load_catalog(Path(args.catalog))
    except ValueError as exc:
        print(f"ppm: error: {exc}", file=sys.stderr)
        return 2

    packages = catalog["packages"]
    if args.command == "verify":
        print(f"Catalog OK: {len(packages)} package(s); metadata only.")
        return 0
    if args.command == "list":
        if not packages:
            print("No packages in catalog.")
        for pkg in packages:
            print(f'{pkg["name"]:<24} {pkg["version"]:<16} {pkg["architecture"]}')
        return 0

    package = next((p for p in packages if p["name"] == args.name), None)
    if package is None:
        print(f"Package not found: {args.name}", file=sys.stderr)
        return 1

    if args.command == "info":
        print(json.dumps(package, ensure_ascii=False, indent=2))
        return 0

    if args.command == "verify-package":
        if not args.path.is_file():
            print(f"ppm: package file does not exist: {args.path}", file=sys.stderr)
            return 2
        try:
            result = verify_package(str(args.path))
            actual_size = args.path.stat().st_size
            actual_hash = sha256_file(args.path)
        except (OSError, ValueError, zipfile.BadZipFile) as exc:
            print(f"ppm: package verification failed: {exc}", file=sys.stderr)
            return 2
        if result["name"] != package["name"] or result["version"] != package["version"]:
            print("ppm: package identity does not match catalog", file=sys.stderr)
            return 2
        if result["architecture"] != package["architecture"]:
            print("ppm: package architecture does not match catalog", file=sys.stderr)
            return 2
        if package.get("size") is not None and actual_size != package["size"]:
            print("ppm: package size does not match catalog", file=sys.stderr)
            return 2
        if package.get("sha256") is not None and actual_hash != package["sha256"]:
            print("ppm: package SHA-256 does not match catalog", file=sys.stderr)
            return 2
        print(f'{package["name"]}: archive valid; {result["verified_files"]} payload file(s); catalog metadata OK')
        return 0

    expected = package.get("sha256")
    if expected is None:
        print(
            f"{args.name}: no SHA-256 is published in the catalog; cannot verify.",
            file=sys.stderr,
        )
        return 2
    try:
        actual = sha256_file(args.path)
    except OSError as exc:
        print(f"ppm: cannot read file: {exc}", file=sys.stderr)
        return 2
    if actual != expected:
        print(f"{args.name}: SHA-256 mismatch", file=sys.stderr)
        return 2
    print(f"{args.name}: SHA-256 OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
