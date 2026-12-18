#!/usr/bin/env python3
"""Read-only verifier for a staged PRO repository."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path, PurePosixPath
from pro_verify import verify_package

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
VERSION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+_-]{0,63}$")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9+.-]{0,63}$")
SUPPORTED_TARGETS = {"amd64", "arm64"}

def verify_repository(root: Path, target_arch: str | None = None) -> dict:
    if target_arch is not None and target_arch not in SUPPORTED_TARGETS:
        raise ValueError("target architecture must be amd64 or arm64")
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("repository root is missing, not a directory, or is a symlink")
    root = root.resolve()
    metadata_dir = root / "metadata"
    if metadata_dir.is_symlink() or not metadata_dir.is_dir():
        raise ValueError("metadata directory is missing or is a symlink")
    index_path = metadata_dir / "index.json"
    if not index_path.is_file() or index_path.is_symlink():
        raise ValueError("metadata/index.json is missing or not a regular file")
    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read repository index: {exc}") from exc
    if not isinstance(index, dict) or index.get("format") != 1:
        raise ValueError("unsupported repository index format")
    if not isinstance(index.get("repository"), str) or not index["repository"].strip():
        raise ValueError("repository name is missing")
    sequence = index.get("sequence")
    if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 1:
        raise ValueError("repository sequence must be a positive integer")
    records = index.get("packages")
    if not isinstance(records, list):
        raise ValueError("packages must be a list")
    seen = set()
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("package record must be an object")
        name, version, arch = record.get("name"), record.get("version"), record.get("architecture")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name):
            raise ValueError("invalid package name in index")
        if name in seen:
            raise ValueError(f"duplicate package name: {name}")
        seen.add(name)
        if not isinstance(version, str) or not VERSION_RE.fullmatch(version):
            raise ValueError(f"unsafe package version: {version!r}")
        if arch not in {"amd64", "arm64", "all"}:
            raise ValueError(f"unsupported architecture for {name}")
        if target_arch is not None and arch not in {"all", target_arch}:
            raise ValueError(f"architecture mismatch for {name}: package is {arch}, target is {target_arch}")
        filename = record.get("filename")
        if not isinstance(filename, str) or "\\" in filename:
            raise ValueError(f"unsafe filename for {name}")
        rel = PurePosixPath(filename)
        if rel.is_absolute() or any(part in {"", ".", ".."} for part in rel.parts):
            raise ValueError(f"unsafe filename for {name}")
        if not filename.startswith(f"packages/{name}/{version}/"):
            raise ValueError(f"package path does not match identity for {name}")
        candidate = root / Path(*rel.parts)
        current = root
        for part in rel.parts:
            current = current / part
            if current.is_symlink():
                raise ValueError(f"symlink path component is not allowed: {filename}")
        target = candidate.resolve()
        if root not in target.parents:
            raise ValueError(f"package path escapes repository for {name}")
        if not candidate.is_file():
            raise ValueError(f"package file missing or not regular: {filename}")
        size, digest = record.get("size"), record.get("sha256")
        if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
            raise ValueError(f"invalid size for {name}")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            raise ValueError(f"invalid SHA-256 for {name}")
        data = candidate.read_bytes()
        if len(data) != size:
            raise ValueError(f"size mismatch for {name}")
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {name}")
        result = verify_package(str(candidate))
        if (result["name"], result["version"], result["architecture"]) != (name, version, arch):
            raise ValueError(f"archive identity mismatch for {name}")
    return {"valid": True, "repository": index["repository"], "sequence": sequence,
            "packages": len(records), "signed": False, "target_architecture": target_arch}

def main():
    parser = argparse.ArgumentParser(description="Verify a local PRO repository without installing packages")
    parser.add_argument("repository_dir", type=Path)
    parser.add_argument("--architecture", choices=sorted(SUPPORTED_TARGETS),
                        help="require packages compatible with this target architecture")
    args = parser.parse_args()
    try:
        result = verify_repository(args.repository_dir, args.architecture)
    except (OSError, ValueError) as exc:
        print(f"pro-repo-verify: error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
