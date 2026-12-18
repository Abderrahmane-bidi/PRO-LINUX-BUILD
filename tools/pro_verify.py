#!/usr/bin/env python3
"""Inspect and verify a prototype .pro ZIP package without extracting or executing it."""
import argparse, hashlib, json, re, stat, zipfile
from pathlib import PurePosixPath

MAX_ENTRIES = 10000
MAX_TOTAL_SIZE = 512 * 1024 * 1024
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

def safe_member(name):
    p = PurePosixPath(name)
    return bool(name) and not p.is_absolute() and "\\" not in name and all(x not in {"", ".", ".."} for x in p.parts)

def verify_package(path):
    with zipfile.ZipFile(path, "r") as archive:
        infos = archive.infolist()
        names = [x.filename for x in infos]
        if len(infos) > MAX_ENTRIES:
            raise ValueError("package contains too many entries")
        if len(names) != len(set(names)):
            raise ValueError("duplicate archive entries are not allowed")
        total = 0
        for item in infos:
            if not safe_member(item.filename):
                raise ValueError(f"unsafe archive path: {item.filename}")
            mode = item.external_attr >> 16
            file_type = stat.S_IFMT(mode)
            if file_type == stat.S_IFLNK:
                raise ValueError(f"symbolic links are not allowed: {item.filename}")
            if file_type and file_type not in {stat.S_IFREG, stat.S_IFDIR}:
                raise ValueError(f"unsupported archive entry type: {item.filename}")
            total += item.file_size
            if total > MAX_TOTAL_SIZE:
                raise ValueError("package exceeds maximum uncompressed size")
        if "manifest.json" not in names:
            raise ValueError("manifest.json is missing")
        try:
            manifest = json.loads(archive.read("manifest.json"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("manifest.json is not valid UTF-8 JSON") from exc
        if not isinstance(manifest, dict) or manifest.get("format") != 1:
            raise ValueError("unsupported manifest format")
        for field in ("name", "version", "architecture", "description", "license"):
            if not isinstance(manifest.get(field), str) or not manifest[field].strip():
                raise ValueError(f"manifest field {field!r} must be a non-empty string")
        payload = manifest.get("payload")
        if not isinstance(payload, list) or not payload:
            raise ValueError("manifest payload must be a non-empty list")
        expected, count = {"manifest.json"}, 0
        for entry in payload:
            if not isinstance(entry, dict):
                raise ValueError("payload entries must be objects")
            rel, size, digest = entry.get("path"), entry.get("size"), entry.get("sha256")
            if not isinstance(rel, str) or not safe_member(rel):
                raise ValueError("payload contains an unsafe path")
            member = "payload/" + rel
            if member in expected:
                raise ValueError(f"duplicate payload path: {rel}")
            if member not in names:
                raise ValueError(f"payload file is missing: {rel}")
            if not isinstance(size, int) or isinstance(size, bool) or size < 0:
                raise ValueError(f"invalid size for payload: {rel}")
            if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
                raise ValueError(f"invalid SHA-256 for payload: {rel}")
            data = archive.read(member)
            if len(data) != size:
                raise ValueError(f"size mismatch for payload: {rel}")
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"SHA-256 mismatch for payload: {rel}")
            expected.add(member)
            count += 1
        if set(names) != expected:
            raise ValueError("archive/manifest mismatch: unexpected or missing entries")
    return {"valid": True, "name": manifest["name"], "version": manifest["version"],
            "architecture": manifest["architecture"], "verified_files": count}

def main():
    parser = argparse.ArgumentParser(description="Verify a .pro package without extracting or executing it")
    parser.add_argument("package")
    args = parser.parse_args()
    try:
        result = verify_package(args.package)
    except (OSError, zipfile.BadZipFile, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
