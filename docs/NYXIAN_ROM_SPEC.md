# Nyxian ROM compatibility research

**Status: research only — JAILBOX does not yet build a bootable Nyxian ROM.**

This document records the public Nyxian ROM contract discovered in the upstream `emexlab/Nyxian` source, especially `RomGen.py` and the ROM trust implementation. It replaces assumptions based on JAILBOX's unrelated draft ZIP format.

## 1. Archive and manifest contract

A ROM ZIP contains exactly one top-level directory. That directory contains `manifest.plist` and the ROM payload. The manifest uses these Nyxian keys:

- `NXRomManifestVersion` — integer
- `NXRomIdentifier` — reverse-DNS identifier
- `NXRomName` — display name
- `NXRomVersion` — release version
- `NXRomMinimumNyxianVersion` — minimum Nyxian version
- `NXRomExecutable` — path to the ROM executable, which must exist in the archive
- `NXRomSecurityVersion` — positive integer, increased for every release to prevent rollback

JAILBOX's current `JBPackageFormatVersion` / `JBFiles` manifest is a separate experimental format and is **not** accepted as a Nyxian ROM manifest.

## 2. Integrity and signatures

Nyxian's public ROM generator describes two distinct signed structures:

- `NXRomFiles.plist`: a signed inventory of files, directories and symlinks, including hashes. It is signed by the same developer key as the release.
- A release signature footer with magic `NXROM001`, covering the archive digest.

The signing key is ECDSA P-256. A ROM must be signed by a public key present in emexLabs' TrustStore and authorized for that ROM identifier. The developer portal is the documented route to register the public key and prove control of its private key. A self-generated key alone is not trusted by Nyxian.

The public source also documents a separate signed-release/ticket step for device installation on newer bootloaders. A valid ZIP or a signature that verifies against an unregistered key is not enough to establish that Nyxian will boot it.

**JAILBOX will not attempt to extract, imitate, bypass, or replace emexLabs' private keys or TrustStore.** We can create and verify our own development key, but Nyxian acceptance requires the official registration/authorization process.

## 3. Mach-O and runtime requirements

The upstream generator checks Mach-O files and their code signatures. It builds a signed file inventory that accounts for the code-signature changes Nyxian makes while flashing. The ROM also needs a real executable and a compatible runtime payload; an inert README or placeholder file is not a bootable environment.

A .p12 developer certificate is used by Nyxian's app installation/import workflow and for app re-signing during flashing. It is not the ROM release key and does not by itself authorize a ROM.

## 4. JAILBOX work plan

1. Keep the existing JB ZIP builder as a harmless package-format test; do not label its output a Nyxian ROM.
2. Build a read-only inspector for Nyxian ROM ZIPs: archive layout, manifest fields, file-list presence, footer presence, and safe-path checks.
3. Add a compatibility report that distinguishes structural validity from cryptographic validity and TrustStore authorization.
4. Only after a legitimate developer key is registered and a real runtime payload exists, implement a ROM build/sign/verify pipeline against the documented public contract.
5. Test only with an authorized development ROM and Nyxian's normal recovery/flash flow.

## 5. Primary upstream references

- Nyxian source: https://github.com/emexlab/Nyxian
- ROM generator: https://github.com/emexlab/Nyxian/blob/main/RomGen.py
- Nyxian overview: https://emexlabs.org/Nyxian/
- Nyxian installation and certificate import: https://www.nyxian.app/Nyxian/docs/installation/
- Switzach installation guide: https://emexlab.org/Nyxian/docs/switzach/

This is a compatibility research note, not a claim that JAILBOX has implemented Nyxian's bootloader, ROM runtime, signing infrastructure, or jailbreak functionality.
