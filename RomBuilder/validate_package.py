#!/usr/bin/env python3
"""Validate a JAILBOX draft ZIP and all file hashes in its manifest."""
import hashlib
import plistlib
import sys
import zipfile
from pathlib import PurePosixPath

def fail(message):
    raise SystemExit("JAILBOX validator: " + message)

def main(path):
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        fail(str(exc))
    with archive:
        bad = archive.testzip()
        if bad:
            fail("corrupt ZIP member: " + bad)
        infos = [i for i in archive.infolist() if not i.is_dir()]
        names = [i.filename for i in infos]
        if len(names) != len(set(names)):
            fail("duplicate ZIP paths")
        tops = {n.split("/", 1)[0] for n in names}
        if len(tops) != 1:
            fail("archive must contain exactly one top-level directory")
        top = next(iter(tops))
        manifest_name = top + "/manifest.plist"
        if manifest_name not in names:
            fail("missing " + manifest_name)
        for name in names:
            p = PurePosixPath(name)
            if p.is_absolute() or "\\" in name or any(x in ("", ".", "..") for x in p.parts):
                fail("unsafe path: " + name)
            info = archive.getinfo(name)
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                fail("symlink not allowed: " + name)
        try:
            manifest = plistlib.loads(archive.read(manifest_name))
        except Exception as exc:
            fail("invalid manifest: " + str(exc))
        required = ("JBPackageFormatVersion", "JBIdentifier", "JBName", "JBVersion", "JBMinimumOSVersion", "JBFiles")
        for key in required:
            if key not in manifest:
                fail("manifest missing " + key)
        if manifest["JBPackageFormatVersion"] != 1:
            fail("unsupported package format version")
        ident = manifest["JBIdentifier"]
        parts = ident.split(".") if isinstance(ident, str) else []
        if len(parts) < 2 or any(not part or not part.replace("_", "a").replace("-", "a").isalnum() for part in parts):
            fail("invalid JBIdentifier")
        if not isinstance(manifest["JBFiles"], list):
            fail("JBFiles must be an array")
        for item in manifest["JBFiles"]:
            if not isinstance(item, dict):
                fail("JBFiles entries must be dictionaries")
            rel = item.get("path", "")
            digest = item.get("sha256", "")
            relpath = PurePosixPath(rel) if isinstance(rel, str) else PurePosixPath("")
            if not isinstance(rel, str) or not rel or relpath.is_absolute() or "\\" in rel or any(x in ("", ".", "..") for x in relpath.parts):
                fail("invalid manifest path")
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                fail("invalid SHA-256 for " + rel)
            full = top + "/" + rel
            if full not in names:
                fail("manifest file missing from ZIP: " + rel)
            actual = hashlib.sha256(archive.read(full)).hexdigest()
            if actual != digest:
                fail("hash mismatch: " + rel)
        print("OK: package structure and listed file hashes are valid.")
        print("NOTE: integrity validation is not publisher authentication or a boot test.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        fail("usage: python3 validate_package.py package.zip")
    main(sys.argv[1])
