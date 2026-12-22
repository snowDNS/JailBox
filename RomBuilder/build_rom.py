#!/usr/bin/env python3
"""Build a deterministic-layout JAILBOX draft ZIP and validate it."""
import hashlib
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "ROM"
OUT = ROOT / "dist" / "JAILBOX-ROM.zip"
MANIFEST = "manifest.plist"

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def safe_rel(path):
    rel = path.relative_to(ROM).as_posix()
    p = PurePosixPath(rel)
    if p.is_absolute() or "\\" in rel or any(part in ("", ".", "..") for part in p.parts):
        raise ValueError("unsafe ROM path: " + rel)
    return rel

def main():
    if not ROM.is_dir():
        raise SystemExit("Missing ROM directory")
    payload_files = sorted(p for p in ROM.rglob("*") if p.is_file() and p.name != MANIFEST)
    if not payload_files:
        raise SystemExit("ROM has no payload files")
    entries = []
    for path in payload_files:
        rel = safe_rel(path)
        entries.append({"path": rel, "sha256": sha256(path.read_bytes())})

    manifest = {
        "JBPackageFormatVersion": 1,
        "JBIdentifier": "org.jailbox.sample",
        "JBName": "JAILBOX Sample Environment",
        "JBVersion": "0.1.0",
        "JBMinimumOSVersion": "17.0",
        "JBFiles": entries,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="jailbox-build-") as tmp:
        stage = Path(tmp) / "JAILBOX"
        stage.mkdir()
        for src in payload_files:
            rel = Path(safe_rel(src))
            dst = stage / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        (stage / MANIFEST).write_bytes(plistlib.dumps(manifest, fmt=plistlib.FMT_XML, sort_keys=True))
        with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for path in sorted(stage.rglob("*")):
                if path.is_file():
                    zf.write(path, path.relative_to(stage.parent).as_posix())
    validator = ROOT / "RomBuilder" / "validate_package.py"
    subprocess.run([sys.executable, str(validator), str(OUT)], check=True)
    print("Created:", OUT)
    print("Size:", OUT.stat().st_size, "bytes")
    print("SHA256:", sha256(OUT.read_bytes()))

if __name__ == "__main__":
    main()
