# Security Policy

## Reporting a vulnerability

Do not publish exploitable details, credentials, personal information, or proof-of-concept attacks in public issues or discussions.

Use GitHub private vulnerability reporting if it is enabled for this repository. Otherwise, contact the repository owner through an established private channel. Include the affected component, impact, and safe reproduction steps using only accounts and data you own or are authorized to test.

Do not access, alter, download, or disclose another person's data. Stop testing if private information is encountered.

## Supported release

The default branch is the current development baseline. Older snapshots and backup branches are not guaranteed to receive security fixes. Confirm the exact commit and deployment version before reporting a finding.

## Scope and limitations

Automated checks and repository reviews do not constitute a penetration test, independent security certification, or guarantee that no vulnerabilities exist. Production security also depends on hosting configuration, secrets, identity, database permissions, backups, monitoring, and operational procedures.

## Secret handling

Never commit API keys, passwords, access tokens, private keys, service-role credentials, production configuration, or customer data. If a credential may have been exposed, notify the owner privately and follow the provider's incident-response process. Do not reproduce the credential in a report.
