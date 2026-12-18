#!/usr/bin/env python3
"""PRO Package Manager prototype (metadata-only; no system changes).

This first milestone reads a local JSON package catalog. It deliberately does
not install, remove, upgrade, or execute package payloads.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9+.-]{0,63}$")
ARCHES = {"amd64", "arm64", "all"}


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
        if digest is not None and (not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise ValueError(f"{name}: sha256 must be 64 lowercase hex characters")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(prog="ppm", description="PRO Package Manager — safe metadata prototype")
    parser.add_argument("--catalog", default="pro-packages/catalog.json", help="path to package catalog")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="list packages in the catalog")
    info = sub.add_parser("info", help="show package metadata")
    info.add_argument("name")
    sub.add_parser("verify", help="validate catalog metadata")
    args = parser.parse_args()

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

    for pkg in packages:
        if pkg["name"] == args.name:
            print(json.dumps(pkg, ensure_ascii=False, indent=2))
            return 0
    print(f"Package not found: {args.name}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
