#!/usr/bin/env python3
"""Build deterministic, non-executable PRO .pro archive packages.

The builder only packages regular files. It does not install or run package content.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9+.-]{0,63}$")
ARCHES = {"amd64", "arm64", "all"}
EPOCH = (1980, 1, 1, 0, 0, 0)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def collect_payload(source: Path, output: Path) -> list[tuple[str, Path, bytes]]:
    if not source.is_dir():
        raise ValueError("source must be an existing directory")
    source = source.resolve()
    output = output.resolve()
    try:
        output.relative_to(source)
    except ValueError:
        pass
    else:
        raise ValueError("output archive must be outside the source directory")

    entries = []
    for root, dirs, files in os.walk(source, followlinks=False):
        root_path = Path(root)
        dirs.sort()
        files.sort()
        for directory in list(dirs):
            candidate = root_path / directory
            if candidate.is_symlink():
                raise ValueError(f"symlink directories are not allowed: {candidate}")
        for filename in files:
            path = root_path / filename
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode):
                raise ValueError(f"symlink files are not allowed: {path}")
            if not stat.S_ISREG(info.st_mode):
                raise ValueError(f"only regular files are allowed: {path}")
            relative = path.relative_to(source).as_posix()
            pure = PurePosixPath(relative)
            if pure.is_absolute() or any(part in {"", ".", ".."} for part in pure.parts):
                raise ValueError(f"unsafe payload path: {relative}")
            entries.append((relative, path, path.read_bytes()))
    if not entries:
        raise ValueError("source directory contains no regular files")
    return entries


def build_package(source: Path, output: Path, name: str, version: str,
                  architecture: str, description: str, license_name: str) -> dict:
    if not NAME_RE.fullmatch(name):
        raise ValueError("invalid package name")
    if not version or version.strip() != version:
        raise ValueError("version must be a non-empty trimmed string")
    if architecture not in ARCHES:
        raise ValueError("unsupported architecture")
    if not description.strip() or not license_name.strip():
        raise ValueError("description and license must be non-empty")

    entries = collect_payload(source, output)
    manifest = {
        "format": 1,
        "name": name,
        "version": version,
        "architecture": architecture,
        "description": description,
        "license": license_name,
        "payload": [
            {"path": relative, "size": len(data), "sha256": sha256_bytes(data)}
            for relative, _path, data in entries
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=".pro-pack-", suffix=".tmp",
                                           dir=output.parent)
    os.close(fd)
    temporary = Path(temporary_name)
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED,
                             compresslevel=9) as archive:
            manifest_info = zipfile.ZipInfo("manifest.json", EPOCH)
            manifest_info.compress_type = zipfile.ZIP_DEFLATED
            manifest_info.external_attr = (stat.S_IFREG | 0o644) << 16
            manifest_info.create_system = 3
            archive.writestr(manifest_info,
                             json.dumps(manifest, sort_keys=True, separators=(",", ":")))
            for relative, _path, data in entries:
                info = zipfile.ZipInfo(f"payload/{relative}", EPOCH)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                info.create_system = 3
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED,
                                 compresslevel=9)
        temporary.replace(output)
    finally:
        if temporary.exists():
            temporary.unlink()

    package_bytes = output.read_bytes()
    return {"file": str(output), "size": len(package_bytes),
            "sha256": sha256_bytes(package_bytes), "manifest": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a deterministic PRO .pro archive (no install/run)")
    parser.add_argument("source", type=Path, help="directory containing package files")
    parser.add_argument("output", type=Path, help="output .pro archive path")
    parser.add_argument("--name", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--architecture", required=True, choices=sorted(ARCHES))
    parser.add_argument("--description", required=True)
    parser.add_argument("--license", required=True, dest="license_name")
    args = parser.parse_args()
    try:
        result = build_package(args.source, args.output, args.name, args.version,
                               args.architecture, args.description, args.license_name)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
