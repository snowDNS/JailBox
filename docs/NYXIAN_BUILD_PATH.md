# Nyxian ROM build path

This document records the concrete upstream build path and the work required before JAILBOX can produce a Nyxian-compatible ROM.

## What the upstream generator actually does

The public Nyxian `RomGen.py` exposes a `generate` command. It does not turn an arbitrary ZIP or a `.p12` certificate into a ROM. It stages a ROM template from a complete Nyxian source checkout, including the `LindChain/ProcEnvironment` runtime, optional `WindowServer` sources, framework stubs, a slot entry point, and a Hello app. The generated template is built with its Makefile.

The generator's own header documents these commands:

- `RomGen.py generate <nyxian-root> <out-dir> [--identifier ...] [--name ...]`
- `RomGen.py genkey --name <name>`
- `RomGen.py prove --key <private-key> '<portal-code>'`
- `RomGen.py sign <ROM.zip> --key <private-key>`
- `RomGen.py verify <ROM.zip> --public <public-key> --truststore online`
- `RomGen.py digest <ROM.zip>`

The generated ROM is not ready to boot merely because it compiles or has a valid ZIP layout.

## Build and authorization requirements

1. Obtain the complete upstream Nyxian source tree, including its required submodules and frameworks.
2. Build the generated template with the upstream Makefile in a compatible Apple build environment. The ROM contains iOS Mach-O binaries and frameworks; a generic Linux Python runner cannot produce or code-sign those artifacts.
3. Create a separate ECDSA P-256 ROM signing key using the upstream tool. Keep the private key private.
4. Register the public key for the chosen ROM identifier through the official developer portal and complete its proof-of-key step.
5. Sign the ROM with the registered private key. The upstream signer adds a signed `NXRomFiles.plist` and an `NXROM001` release-signature footer.
6. Verify the archive against the public key and current TrustStore. For bootloader versions requiring release tickets, complete the official signed-release authorization flow as well.
7. Test only on a device and Nyxian version supported by the upstream project, with a recovery path available.

## Certificate distinction

The user's Apple developer `.p12` certificate is used by Nyxian when it re-signs ROM Mach-O code during flashing. It is not the ROM's ECDSA P-256 release-signing key and does not automatically add a ROM key to emexLabs' TrustStore. The two credentials serve different purposes.

## What JAILBOX can do now

- Keep its own installer UI, recovery design, documentation, and structural ZIP inspection.
- Fetch or accept a complete upstream source checkout and invoke the official generator/build steps in a suitable Apple environment.
- Inspect manifest fields, archive paths, file-list structure, and report which cryptographic checks still need the official verifier.

## What is not yet implemented

- A built Nyxian-compatible runtime or bootable ROM.
- The upstream iOS Mach-O build/signing pipeline.
- TrustStore registration or release-ticket authorization.
- A native iOS installer that flashes and boots a ROM.

JAILBOX must not claim Nyxian compatibility until an actual ROM has passed the upstream `RomGen.py verify` checks and a supported device has successfully booted it.

## Upstream references

- [Nyxian source repository](https://github.com/ProjectNyxian/Nyxian)
- [RomGen.py](https://github.com/ProjectNyxian/Nyxian/blob/main/RomGen.py)
- [Nyxian installation guide](https://nyxian.app/Nyxian/docs/installation/)
