# Security model and boundaries

JAILBOX begins as an application-contained user-space project.

## What the prototype can do

- Inspect and validate ZIP packages.
- Verify SHA-256 hashes against a manifest.
- Store and manage files within locations the host iOS app is permitted to access.
- Later, launch compatible user-space components if the iOS app and platform permit it.

## What it does not do

- Escape the iOS application sandbox.
- Obtain kernel privileges.
- Bypass PPL, SPTM, code-signing enforcement, or entitlements.
- Install a second native iOS operating system on the device.
- Turn a developer certificate (.p12) into a jailbreak or platform trust.

## Signing

A developer .p12 certificate can be relevant to signing an app for installation under Apple's supported signing rules. It is not a ROM trust key and does not authorize arbitrary system code.

JAILBOX package signing, if implemented, will be a separate application-level authenticity check. Private keys must remain private and must never be committed to this repository.

## Safe development rule

Early tests use inert sample files and never flash, overwrite, or delete system data. Recovery functionality must be designed as an app-level restore mechanism first.
