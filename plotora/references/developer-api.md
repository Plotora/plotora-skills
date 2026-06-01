# Plotora Developer API Reference

## Base URLs

- Production: `https://plotora.ai/api/v1`
- Local development: `http://localhost:3000/api/v1`

Authenticate every request with:

```http
Authorization: Bearer $PLOTORA_API_KEY
```

API keys are created in `/{locale}/app/developers/api-key`. Raw keys are only
shown once.

## Scopes

Use keys with the minimum scopes needed:

| Scope | Required for |
| --- | --- |
| `projects:read` | `GET /projects` |
| `models:read` | `GET /models` |
| `image:generate` | `POST /images/generations` |
| `video:generate` | `POST /videos/generations` |
| `tasks:read` | `GET /generation-tasks/{taskId}` |
| `usage:read` | `GET /usage` |

The Developer API also supports `webhooks:write`, but this skill should not
manage webhook endpoints.

## Error Envelope

Errors use:

```json
{
  "error": {
    "code": "unauthorized",
    "message": "Missing Authorization bearer token.",
    "requestId": "req_xxxxx",
    "details": {}
  }
}
```

Common codes include `unauthorized`, `forbidden`, `invalid_request`,
`project_not_found`, `insufficient_credits`, `model_unavailable`,
`generation_failed`, `rate_limited`, and `scope_denied`.

## Rate Limits

Successful responses include `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and
`X-RateLimit-Reset`. `429` responses also include `Retry-After`.

Current defaults:

| Limit | Value |
| --- | --- |
| API key image generation | 60 requests/minute |
| API key video generation | 12 requests/minute |
| API key read endpoints | 120 requests/minute |
| Account-level Developer API | 300 requests/minute |

## Endpoints

### List Projects

```http
GET /projects
```

Returns projects the API key owner can use for generation.

### List Models

```http
GET /models
```

Returns supported text-to-image and text-to-video models, capabilities, and
default credit values.

### Create Image Generation

```http
POST /images/generations
Content-Type: application/json
```

Request fields:

| Field | Required | Notes |
| --- | --- | --- |
| `projectId` | yes | Use `GET /projects` to discover ids. |
| `prompt` | yes | 2 to 3000 characters. |
| `model` | no | Defaults to current text-to-image default. |
| `aspectRatio` | no | Must be supported by the selected model. |
| `resolution` | no | One of `1k`, `2k`, `4k`, subject to plan access. |
| `quality` | no | One of `low`, `medium`, `high`. |
| `imageCount` | no | 1 to 4. |

Example:

```json
{
  "projectId": "51707627-e16d-4a64-af08-65fde4826c7c",
  "prompt": "A cinematic product photo of a perfume bottle on wet glass.",
  "model": "gpt_image_2",
  "aspectRatio": "1:1",
  "resolution": "1k",
  "quality": "medium",
  "imageCount": 1
}
```

### Create Video Generation

```http
POST /videos/generations
Content-Type: application/json
```

Request fields:

| Field | Required | Notes |
| --- | --- | --- |
| `projectId` | yes | Use `GET /projects` to discover ids. |
| `prompt` | yes | 2 to 3000 characters. |
| `audience` | yes | At least 2 characters. |
| `model` | no | Defaults to current text-to-video default. |
| `aspectRatio` | no | Usually `16:9` or `9:16`, subject to support. |
| `resolution` | no | Usually `720p`, `768p`, or `1080p`, subject to access. |
| `durationSeconds` | no | Model-dependent duration. |
| `videoCount` | no | 1 to 4. |
| `generateAudio` | no | Defaults to `true` when supported. |

Example:

```json
{
  "projectId": "51707627-e16d-4a64-af08-65fde4826c7c",
  "prompt": "A short product ad video for a new running shoe.",
  "audience": "urban runners",
  "model": "seedance_2_text_to_video",
  "aspectRatio": "16:9",
  "resolution": "720p",
  "durationSeconds": 5,
  "videoCount": 1,
  "generateAudio": true
}
```

### Get Generation Task

```http
GET /generation-tasks/{taskId}
```

Returns status, type, project id, `createdVia`, credits, failure reason, output
assets, and timestamps. Final statuses are `completed` and `failed`.

### Usage

```http
GET /usage?days=30
```

Optional query parameters:

| Param | Notes |
| --- | --- |
| `days` | Positive integer, capped at 90. Defaults to 30. |
| `projectId` | Limit to one allowed project. |
| `apiKeyId` | May only target the calling API key. |
