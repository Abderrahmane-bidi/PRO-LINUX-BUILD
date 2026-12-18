# PRO Packages — repository specification

This directory defines the initial design for the PRO LINUX package ecosystem.

## Initial model

The first generation is a curated PRO repository layered on top of Debian. PRO packages may depend on Debian libraries and system components. This is an intentional compatibility stage, not full distribution independence.

## Required package metadata

Each package must eventually declare:

- unique package name and semantic version
- architecture (for example amd64 or all)
- description and maintainer
- dependencies and conflicts
- source revision and build recipe
- SHA-256 artifact digest
- license and upstream source
- signing/provenance information

## Repository security

A production repository must use signed metadata and authenticated release keys. Clients must verify signatures and hashes before installation. Never trust a package solely because it is hosted under the PRO name.

## Current status

Specification only. No package index, signing keys, binary packages, or production installer are provided yet. Debian APT/dpkg remain the package installation system for current PRO LINUX builds.
