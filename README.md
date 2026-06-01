# Plotora Skills

Installable agent skills for Plotora.

## Skills

- `plotora/`: Generate images and videos through the Plotora Developer API,
  inspect projects and models, poll tasks, and review usage.

## Install

List available skills from this repository:

```bash
npx skills add Plotora/plotora-skills --list
```

Install globally for your current agent:

```bash
npx skills add Plotora/plotora-skills --skill plotora -g -y
```

Install globally for selected agents:

```bash
npx skills add Plotora/plotora-skills --skill plotora \
  -a codex -a claude-code -a cursor -g -y
```

Replace the `-a` values with whichever agents you use, or omit `-a` to let the
`skills` CLI use its default detection flow. Restart or reload your agent after
installing if it does not pick up new skills live.

## Configuration

Create a Plotora API key in `/{locale}/app/developers/api-key`, then expose it
to the agent environment:

```bash
export PLOTORA_API_KEY="plora_sk_..."
```

For local development, also set:

```bash
export PLOTORA_BASE_URL="http://localhost:3000/api/v1"
```

Python is not required to use the skill. The agent can call the Plotora
Developer API directly over HTTPS with `curl` or any native HTTP tool. The
bundled Python helper is optional and mainly exists for deterministic local
automation and tests.

## Development

Run the same checks as CI:

```bash
python3 scripts/validate_skill.py plotora
python3 -m json.tool skills.sh.json > /dev/null
python3 -m py_compile plotora/scripts/plotora_api.py scripts/validate_skill.py scripts/check_openapi_coverage.py
python3 -m unittest discover -s tests -v
NPM_CONFIG_CACHE="$(mktemp -d)" npm exec --yes --package skills -- skills add . --list
```

When the Plotora app repo is available, also check the skill reference against
the Developer API OpenAPI contract:

```bash
python3 scripts/check_openapi_coverage.py \
  --openapi ../Plotora/docs/openapi/developer-api.yaml
```

## Release

Use Git tags for skill releases:

```bash
git tag v0.1.0
git push origin v0.1.0
```

The skill should stay installable from `main`, but production docs and the
Plotora developer console can pin a release tag when stability matters.

## Security

Do not commit Plotora API keys or production response payloads. See
`SECURITY.md` for vulnerability reporting and secret-handling guidance.
