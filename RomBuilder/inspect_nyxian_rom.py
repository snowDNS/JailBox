#!/usr/bin/env python3
"""Read-only structural inspector for Nyxian ROM ZIPs.

This does not verify ECDSA signatures or TrustStore authorization and never
extracts or flashes the archive. Use the official Nyxian RomGen tooling for
cryptographic verification.
"""
import io
import os
import plistlib
import struct
import sys
import zipfile
from pathlib import PurePosixPath

FOOTER = struct.Struct("<72sQI8s")
MAGIC = b"NXROM001"
MANIFEST_KEYS = (
    "NXRomManifestVersion", "NXRomIdentifier", "NXRomName", "NXRomVersion",
    "NXRomMinimumNyxianVersion", "NXRomExecutable", "NXRomSecurityVersion",
)


def inspect(path):
    report = []
    try:
        raw_size = os.path.getsize(path)
        with open(path, "rb") as stream:
            stream.seek(max(0, raw_size - FOOTER.size))
            tail = stream.read(FOOTER.size)
        footer_ok = False
        if len(tail) == FOOTER.size:
            signature, archive_length, signature_length, magic = FOOTER.unpack(tail)
            footer_ok = (
                magic == MAGIC and archive_length == raw_size - FOOTER.size
                and 8 <= signature_length <= 72 and not any(signature[signature_length:])
            )
        report.append(("release footer", "present / structurally valid" if footer_ok else "missing or malformed"))
        zip_length = archive_length if footer_ok else raw_size
        with open(path, "rb") as stream:
            data = stream.read(zip_length)
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if archive.testzip() is not None:
                raise ValueError("ZIP CRC check failed")
            infos = [item for item in archive.infolist() if item.filename and not item.filename.startswith("__MACOSX/")]
            names = [item.filename for item in infos]
            if len(names) != len(set(names)):
                raise ValueError("duplicate ZIP paths")
            tops = {name.split("/", 1)[0] for name in names}
            if len(tops) != 1:
                raise ValueError("archive must contain exactly one top-level directory")
            top = next(iter(tops))
            for name in names:
                p = PurePosixPath(name)
                if p.is_absolute() or "\\" in name or any(part in ("", ".", "..") for part in p.parts):
                    raise ValueError("unsafe archive path: " + name)
            manifest_path = top + "/manifest.plist"
            if manifest_path not in names:
                raise ValueError("missing " + manifest_path)
            manifest = plistlib.loads(archive.read(manifest_path))
            if not isinstance(manifest, dict):
                raise ValueError("manifest is not a property-list dictionary")
            missing = [key for key in MANIFEST_KEYS if key not in manifest]
            if missing:
                raise ValueError("manifest missing: " + ", ".join(missing))
            executable = manifest.get("NXRomExecutable")
            executable_path = top + "/" + executable if isinstance(executable, str) else ""
            if not executable_path or executable_path not in names:
                raise ValueError("NXRomExecutable is not present in the archive")
            if type(manifest.get("NXRomManifestVersion")) is not int:
                raise ValueError("NXRomManifestVersion is not an integer")
            if type(manifest.get("NXRomSecurityVersion")) is not int or manifest["NXRomSecurityVersion"] < 1:
                raise ValueError("NXRomSecurityVersion must be a positive integer")
            report.append(("ZIP layout", "valid"))
            report.append(("Nyxian manifest", "required fields present"))
            report.append(("ROM executable", executable))
            files_path = top + "/NXRomFiles.plist"
            if files_path not in names:
                report.append(("NXRomFiles.plist", "missing"))
            else:
                listing = plistlib.loads(archive.read(files_path))
                if not isinstance(listing, dict):
                    report.append(("NXRomFiles.plist", "present but malformed"))
                else:
                    payload, signature = listing.get("payload"), listing.get("signature")
                    if listing.get("format") != 1 or not isinstance(payload, bytes) or not isinstance(signature, bytes):
                        report.append(("NXRomFiles.plist", "present but malformed"))
                    else:
                        body = plistlib.loads(payload)
                        report.append(("NXRomFiles.plist", "present; payload parses" if isinstance(body, dict) else "malformed payload"))
            for key in ("NXRomIdentifier", "NXRomName", "NXRomVersion", "NXRomMinimumNyxianVersion", "NXRomSecurityVersion"):
                report.append((key, str(manifest.get(key))))
    except (OSError, zipfile.BadZipFile, plistlib.InvalidFileException, ValueError, TypeError) as error:
        report.append(("inspection error", str(error)))
    for label, value in report:
        print(f"{label}: {value}")
    print()
    print("LIMITATION: this is structural inspection only. It does NOT verify ECDSA signatures,")
    print("TrustStore membership, ROM identifier authorization, install tickets, or bootability.")
    return 0 if any(label == "ZIP layout" and value == "valid" for label, value in report) else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 inspect_nyxian_rom.py ROM.zip")
    raise SystemExit(inspect(sys.argv[1]))
