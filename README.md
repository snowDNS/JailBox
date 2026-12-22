# JAILBOX

An experimental, user-space iOS environment project.

> **Status:** scaffolding only. This repository does not currently contain a bootable ROM, jailbreak, kernel exploit, PPL/SPTM bypass, or installer. A signed ZIP alone cannot grant those capabilities.

## Project goals

- Define an auditable ROM package format.
- Build a minimal user-space runtime that operates within iOS app sandbox rules.
- Add package integrity checks and a recovery/restore workflow.
- Develop an iOS installer interface after the package/runtime design is validated.

## Repository layout

- `ROM/` — example manifest and ROM format notes.
- `RomBuilder/` — host-side package validation/build tooling.
- `Installer/` — future iOS installer project.
- `Recovery/` — future recovery/restore design.
- `docs/` — architecture, threat model, and development notes.

## Important compatibility note

JAILBOX is an independent project. Its current `JBPackageFormatVersion` packages are **not Nyxian ROMs** and will not be accepted by Nyxian's bootloader or TrustStore. We will not copy emexLabs private signing keys or claim compatibility without implementing and testing the relevant public interfaces.

See [Nyxian ROM compatibility research](docs/NYXIAN_ROM_SPEC.md) for the actual manifest, signed file-list, release-signature, and TrustStore requirements found in the public Nyxian source.

## First milestone

Create and validate a harmless sample package with a manifest and file hashes. This proves the packaging pipeline only; it does not boot an operating system or modify iOS.

## Development

The initial tooling targets Python 3 and should be runnable on a-Shell where supported. Native iOS binaries and signing workflows may require an Apple build environment; GitHub Actions can be evaluated for reproducible builds.

See [ROM format](docs/ROM_FORMAT.md), [security model](docs/SECURITY.md), and the [official Nyxian build path](docs/NYXIAN_BUILD_PATH.md).
