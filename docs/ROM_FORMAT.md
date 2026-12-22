# JAILBOX package format (draft 0.1)

This is an independent, deliberately small package format for early tooling tests. It is **not compatible with Nyxian ROM ZIPs**.

## Archive layout

A package ZIP contains exactly one top-level directory:

```text
JAILBOX/
  manifest.plist
  payload/
    README.txt
```

## Manifest

`manifest.plist` is an XML or binary Apple property list with these required keys:

- `JBPackageFormatVersion`: integer, currently `1`
- `JBIdentifier`: reverse-DNS identifier
- `JBName`: display name
- `JBVersion`: version string
- `JBMinimumOSVersion`: minimum supported iOS version string
- `JBFiles`: array of dictionaries containing `path` and lowercase SHA-256 `sha256`

Paths are relative to the package root. Absolute paths, empty path components, `.`, `..`, and symlinks are disallowed in the first prototype.

## Integrity

The validator checks archive structure, manifest fields, duplicate paths, path traversal, and SHA-256 hashes. This detects accidental or malicious modification but does not establish publisher identity.

A future release-signing design must use a JAILBOX-controlled key and a clearly documented trust model. A self-signed signature is not equivalent to platform authorization and cannot grant additional iOS privileges.

## Current limitation

The sample payload is inert text. No bootloader, kernel, recovery environment, or jailbreak is implemented by this format.
