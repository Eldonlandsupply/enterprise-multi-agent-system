# Security Policy

## Supported versions

Security fixes are applied to the default branch (`main`) of this public
repository. Older commits and unmaintained branches are not supported.

## Reporting a vulnerability

Do not open a public GitHub issue for a suspected vulnerability, leaked
credential, or customer or business data exposure.

Report privately to the repository owner, Matt Tynski, through GitHub's private
vulnerability reporting for this repository when it is enabled, or by contacting
the owner through the GitHub account `Eldonlandsupply`.

Include:

- A description of the issue and the affected component
- Steps to reproduce, without including live secrets or customer data
- The potential impact
- Any suggested remediation

You should receive an acknowledgement after the report is reviewed. Please give
the maintainers a reasonable window to investigate and remediate before any
public disclosure.

## Secret handling

Never commit API keys, webhook secrets, Function keys, Graph tokens, connection
strings, private keys, or OneDrive download URLs. Use Azure Key Vault, GitHub
environment secrets, or local untracked files such as `.env` and
`local.settings.json`.

If a credential is exposed, rotate it immediately in the issuing system, revoke
the old value, and then remove it from git history if it was committed.

## Scope notes

This repository contains an Azure Functions webhook gateway and related
operating guidance. Findings that require production credential rotation,
authentication architecture changes, branch protection, or GitHub/Azure access
changes need owner approval before they are applied.
