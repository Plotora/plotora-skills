# Security Policy

## Reporting a Vulnerability

Report suspected vulnerabilities privately to support@plotora.ai. Do not open
public issues for secrets, authentication bypasses, data exposure, billing
abuse, prompt or output leakage, or Developer API access-control problems.

Include:

- A concise description of the issue.
- Affected skill, script, endpoint, or API scope.
- Reproduction steps with test credentials only.
- Expected impact and any relevant logs with secrets redacted.

## Secret Handling

Never commit Plotora API keys, webhook signing secrets, bearer tokens, cookies,
or production response payloads that contain private user data.

The `plotora` skill expects `PLOTORA_API_KEY` to be provided through the local
agent environment. Raw API keys should not be printed, logged, or stored by
skill scripts.
