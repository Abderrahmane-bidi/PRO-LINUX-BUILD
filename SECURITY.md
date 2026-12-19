# PRO LINUX Security Policy

## Supported releases
Security support is provided only for releases explicitly marked as supported on the official project website. Development builds and preview ISOs are not production-supported.

## Reporting a vulnerability
Please do not publish exploitable vulnerability details in a public issue. Contact the maintainers privately using the security contact published in the repository or official website. Include:
- affected release, component and version;
- impact and conditions required to reproduce;
- a minimal proof or log with personal data and secrets removed;
- a safe way for maintainers to contact you.

Do not include passwords, tokens, private keys or other credentials.

## Response process
Maintainers will acknowledge a report when possible, assess severity and affected versions, coordinate a fix, test the fix, and publish an advisory after a reasonable remediation period. Timelines depend on severity and maintainer availability; no response-time guarantee is made.

## Update and trust model
- PRO LINUX is based on Debian. Install Debian security updates promptly.
- PRO-specific packages must be versioned, reviewed and distributed through authenticated APT metadata.
- Repository metadata and packages must be cryptographically signed before a public repository is advertised.
- Never disable APT signature verification or recommend unauthenticated package installation.
- Build credentials and signing keys must be stored as protected secrets, never in Git.
- ISO releases should include SHA-256 checksums and a clear release note.
- Security fixes must not silently remove or weaken Debian security updates.

## Scope
This policy covers the PRO LINUX build system, official project applications and official distribution infrastructure. Third-party software remains subject to its own security policy.
