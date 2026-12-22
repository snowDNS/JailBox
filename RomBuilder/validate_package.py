#!/usr/bin/env python3
"""Validate the structure and SHA-256 manifest of a JAILBOX draft package."""
import hashlib
import plistlib
import re
import sys
import zipfile
from pathlib import PurePosixPath

def fail(message):
    raise SystemExit("JAILBOX validator: " + message)

def main(path):
    try:
        z = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        fail(str(exc))
    with z:
        bad = z.testzip()
        if bad:
            fail("corrupt ZIP member: " + bad)
        infos = [i for i in z.infolist() if not i.is_dir()]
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
            info = z.getinfo(name)
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                fail("symlink not allowed in draft format: " + name)
        try:
            m = plistlib.loads(z.read(manifest_name))
        except Exception as exc:
            fail("invalid manifest: " + str(exc))
        required = ("JBPackageFormatVersion", "JBIdentifier", "JBName", "JBVersion", "JBMinimumOSVersion", "JBFiles")
        for key in required:
            if key not in m:
                fail("manifest missing " + key)
        if m["JBPackageFormatVersion"] != 1:
            fail("unsupported package format version")
        if not re.fullmatch(r"[A-Za-z0-9_-]+(?:\\.[A-Za-z0-9_-]+)+", m["JBIdentifier"]):
            fail("invalid JBIdentifier")
        if not isinstance(m["JBFiles"], list):
            fail("JBFiles must be an array")
        listed = set()
        for item in m["JBFiles"]:
            rel = item.get("path", "")
            digest = item.get("sha256", "")
            if not isinstance(rel, str) or not rel or rel.startswith("/") or ".." in PurePosixPath(rel).parts:
                fail("invalid manifest path")
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                fail("invalid SHA-256 for " + rel)
            full = top + "/" + rel
            if full not in names:
                fail("manifest file missing from ZIP: " + rel)
            actual = hashlib.sha256(z.read(full)).hexdigest()
            if actual != digest:
                fail("hash mismatch: " + rel)
            listed.add(full)
        print("OK: package structure and listed file hashes are valid.")
        print("NOTE: this is integrity validation, not publisher authentication or a boot test.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        fail("usage: python3 validate_package.py package.zip")
    main(sys.argv[1])
