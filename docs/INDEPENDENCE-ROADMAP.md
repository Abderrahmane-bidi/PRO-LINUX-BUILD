# PRO LINUX Independent OS — Foundation Roadmap

**Status:** experimental planning branch  
**Branch:** `pro-independent-foundation`  
**Current release remains Debian GNU/Linux 13 (Trixie) based.**

## Mission

Build PRO LINUX's own operating-system foundation in stages while preserving a bootable, maintainable system throughout the transition.

## Independence stages

1. **Project identity (now):** define PRO release metadata, naming, configuration, and compatibility policy.
2. **PRO package ecosystem:** establish package naming, metadata, repository layout, signing policy, and reproducible build rules. Initially packages may still depend on Debian libraries.
3. **PRO package tools:** prototype package metadata/index and safe client workflows. Do not replace APT or dpkg until dependency, signature, rollback, and upgrade behavior are proven.
4. **Independent build infrastructure:** create reproducible root filesystem and ISO pipelines, test in virtual machines, publish checksums and provenance.
5. **Independent base system (long term):** evaluate libc, init, core utilities, toolchain, kernel policy, installer, and security maintenance. This is a major multi-year engineering effort, not a simple Debian rebrand.

## Non-negotiable safety rules

- Never remove Debian, APT, dpkg, or the working boot path from the stable branch during experimentation.
- All foundational changes live on a separate branch until tested.
- Never publish unsigned package indexes or install packages from untrusted sources.
- Require reproducible builds, SHA-256 checksums, signed release metadata, and VM boot tests.
- Keep a documented recovery path and test upgrades before recommending them.

## First milestone

Create the PRO package ecosystem specification and repository skeleton. This milestone does **not** yet provide a functioning package manager or an independent distribution.

## Release policy

The existing Debian-based PRO LINUX ISO remains the supported release until an alternative can install, boot, update, recover, and receive security fixes reliably.
