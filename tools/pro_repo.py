#!/usr/bin/env python3
"""Create a local, unsigned staging tree for the experimental PRO package repository."""
from __future__ import annotations
import argparse, hashlib, json, re, shutil, tempfile
from datetime import datetime, timezone
from pathlib import Path
from pro_verify import verify_package

def build_repository(packages_dir: Path, output_dir: Path, repository: str, sequence: int) -> dict:
    if not repository.strip() or sequence < 1:
        raise ValueError("repository name and positive sequence are required")
    source = packages_dir.resolve()
    output = output_dir.resolve()
    if not source.is_dir():
        raise ValueError("packages directory does not exist")
    if output == source or source in output.parents or output in source.parents:
        raise ValueError("output directory must be separate from packages directory")
    files = sorted(source.glob("*.pro"))
    if not files:
        raise ValueError("no .pro packages found")
    records = []
    seen = set()
    for package in files:
        if package.is_symlink() or not package.is_file():
            raise ValueError(f"package must be a regular file: {package.name}")
        result = verify_package(str(package))
        name = result["name"]
        version = result["version"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+_-]{0,63}", version):
            raise ValueError(f"unsafe package version for repository path: {version!r}")
        if name in seen:
            raise ValueError(f"duplicate package name: {name}")
        seen.add(name)
        data = package.read_bytes()
        rel = Path("packages") / name / version / package.name
        records.append((package, rel, {
            "name": name, "version": result["version"],
            "architecture": result["architecture"],
            "filename": rel.as_posix(), "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }))
    index = {
        "format": 1, "repository": repository, "sequence": sequence,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "packages": [item[2] for item in records],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix=".pro-repo-", dir=output.parent))
    try:
        for src, rel, _record in records:
            destination = temp / rel
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, destination)
        metadata = temp / "metadata"
        metadata.mkdir()
        (metadata / "index.json").write_text(
            json.dumps(index, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8")
        if output.exists():
            raise ValueError("output directory already exists; refusing to overwrite")
        temp.replace(output)
    finally:
        if temp.exists():
            shutil.rmtree(temp)
    return index

def main():
    parser = argparse.ArgumentParser(description="Stage an unsigned local PRO repository; no publishing or signing")
    parser.add_argument("packages_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--repository", default="PRO Experimental")
    parser.add_argument("--sequence", type=int, default=1)
    args = parser.parse_args()
    try:
        index = build_repository(args.packages_dir, args.output_dir, args.repository, args.sequence)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"repository": index["repository"], "sequence": index["sequence"],
                      "packages": len(index["packages"]), "signed": False}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
