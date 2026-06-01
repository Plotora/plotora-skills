---
name: plotora
description: Generate images and videos with Plotora, inspect accessible projects and models, poll generation tasks, and review Developer API usage. Use when a user asks an agent to create Plotora media assets, automate Plotora generation, connect to the Plotora Developer API, or do work similar to the Plotora MCP tools without an MCP client.
---

# Plotora

## Overview

Use Plotora's Developer API to create text-to-image and text-to-video generation
tasks from an agent environment. Treat this skill as the non-MCP companion to
Plotora's remote MCP tools: it uses the same API key scopes, project access,
credit caps, rate limits, and task objects.

## Setup

Require a Plotora Developer API key in the environment:

```bash
export PLOTORA_API_KEY="plora_sk_..."
```

Use `PLOTORA_BASE_URL` only when targeting a non-production Plotora instance:

```bash
export PLOTORA_BASE_URL="http://localhost:3000/api/v1"
```

Never print, commit, or store the raw API key. If authentication fails, ask the
user to create or rotate a key from `/{locale}/app/developers/api-key`.

If `PLOTORA_API_KEY` is missing, stop before making API calls and tell the user
which environment variable to configure for their current agent. Do not ask the
user to paste the key into chat unless their agent has no safer secret/config
mechanism.

## Workflow

1. Confirm `PLOTORA_API_KEY` exists before making requests.
2. List accessible projects and supported models before generation unless the
   user already supplied a project id and model.
3. Create image or video generation tasks with the smallest payload that matches
   the user's request.
4. Poll the returned task id until it reaches `completed` or `failed` when the
   user expects a finished asset.
5. Return output URLs, task ids, failure reasons, and credit usage. Do not hide a
   partial or failed result.

## HTTP Usage

This skill does not require a language runtime. Use HTTPS requests directly from
the agent environment. `curl` examples:

```bash
curl "${PLOTORA_BASE_URL:-https://plotora.ai/api/v1}/projects" \
  -H "Authorization: Bearer $PLOTORA_API_KEY" \
  -H "Accept: application/json" \
  -H "X-Plotora-Client: skill"

curl "${PLOTORA_BASE_URL:-https://plotora.ai/api/v1}/images/generations" \
  -H "Authorization: Bearer $PLOTORA_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-Plotora-Client: skill" \
  -d '{
    "projectId": "project_uuid",
    "prompt": "A cinematic product photo of a perfume bottle on wet glass.",
    "imageCount": 1
  }'
```

The bundled `scripts/plotora_api.py` helper is optional. Use it only when Python
3 is already available and the deterministic CLI is more convenient than raw
HTTP.

## Capabilities

- `list-projects`: discover projects available to the API key.
- `list-models`: inspect supported image and video models.
- `generate-image`: create one or more text-to-image tasks.
- `generate-video`: create one or more text-to-video tasks.
- `get-task`: read status, outputs, credits, and failure reason for a task.
- `wait-task`: poll a task until final status.
- `usage`: read recent Developer API usage.

For exact fields, scopes, limits, and response shapes, read
`references/developer-api.md`.

## Safety Boundaries

Do not create or rotate API keys, change billing, modify webhooks, delete
projects or assets, or perform admin-only operations. This skill is for
generation, discovery, task lookup, and usage inspection only.
