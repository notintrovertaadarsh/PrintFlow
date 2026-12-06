# Security Policy

## Reporting

Do not disclose suspected vulnerabilities in public issues. Contact the repository maintainers privately through GitHub's repository security advisory feature.

## Engineering requirements

- Keep secrets in a managed secret store or GitHub Actions secrets.
- Do not log passwords, tokens, payment secrets, identity-document contents, or signed download URLs.
- Enforce tenant authorization on the server for every tenant-owned resource.
- Verify payment webhooks using the provider signature and raw request body.
- Treat desktop agents as untrusted clients and authenticate each installation.
- Keep customer documents in private storage with short-lived access URLs and enforced retention.
- Keep dependencies updated and review automated security alerts.

## Supported versions

Security fixes target the latest supported release on the default branch.
