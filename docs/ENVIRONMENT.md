# JAILBOX Environment Architecture

Status: design proposal, not an implemented bootstrap.

## What this environment is

JAILBOX will target an app-contained, jailed user-space environment inspired by the workflow demonstrated by Nyxian Recovery and Switzach. It is not a second iOS installation and it is not a device jailbreak.

The environment may provide:
- a separate JAILBOX home screen / launcher;
- an app-private filesystem root (for example, Documents/JAILBOX/rootfs);
- a package database and package installer, after a compatible bootstrap is available;
- a terminal interface that executes only commands supported inside that app-contained environment;
- import and local validation of a PKCS#12 signing identity for the app workflow.

## Components and compatibility

### Switzach
Switzach is an existing third-party jailed environment. JAILBOX must not claim to contain or reproduce it until its source, license, supported iOS versions, and integration interface have been reviewed. Any integration must preserve upstream attribution and license terms.

### Sileo
Sileo is an APT package-manager frontend. It is not itself a jailbreak or a bootstrap. Running it requires a compatible package environment, filesystem layout, package metadata, and the platform integration it expects. JAILBOX will only integrate an official build if its license and runtime requirements permit it; otherwise we will build a compatible package-browser prototype first.

### NewTerm
NewTerm is a jailbreak-oriented terminal app/tweak and cannot simply be copied into an ordinary jailed app. JAILBOX's first terminal will be an independent in-app terminal UI backed by commands available to the app. It will not claim root, unrestricted filesystem access, or compatibility with jailbreak-only commands.

## Milestones

1. Certificate screen: UI prototype exists at UI/certificate.html. PKCS#12 cryptographic validation and secure key handling are not implemented yet.
2. Environment shell: create the JAILBOX launcher, app-private root directory, filesystem browser, and session state.
3. Terminal MVP: implement a command runner limited to the JAILBOX root and explicitly allowed app APIs.
4. Package manager MVP: define package metadata, signature verification, dependency resolution, install/uninstall transactions, and rollback within the app-private root.
5. Upstream compatibility: assess Switzach, Sileo, and package compatibility from their actual source and licenses before attempting integration.

## Security requirements

- Never upload a user's .p12 file or password to GitHub or a remote build service.
- Keep private keys in protected local storage; do not log passwords or key material.
- Treat package repositories and package scripts as untrusted input.
- Reject path traversal, symlinks escaping the environment root, and packages that request host-system changes.
- Make the UI explicit that this is a jailed user-space environment, not a jailbreak.

## Explicit non-goals

- Installing or booting a second copy of iOS.
- Bypassing Apple's boot chain, code signing, sandbox, PPL, or SPTM.
- Modifying the host iOS system partition or injecting into arbitrary system processes.
- Claiming that arbitrary jailbreak tweaks or NewTerm will work in the jailed environment.
