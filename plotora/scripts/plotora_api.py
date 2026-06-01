#!/usr/bin/env python3
"""Small Plotora Developer API helper for agent skills."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


DEFAULT_BASE_URL = "https://plotora.ai/api/v1"
FINAL_STATUSES = {"completed", "failed"}


class PlotoraApiError(RuntimeError):
    def __init__(self, status: int | None, payload: Any):
        self.status = status
        self.payload = payload
        super().__init__(json.dumps(payload, indent=2, sort_keys=True))


def compact_payload(payload: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in payload.items() if value is not None}


def parse_json_object(value: str | None) -> dict[str, Any]:
    if not value:
        return {}

    data = json.loads(value)
    if not isinstance(data, dict):
        raise SystemExit("--json must be a JSON object")

    return data


def request(
    method: str,
    path: str,
    *,
    api_key: str,
    base_url: str,
    body: dict[str, Any] | None = None,
    query: dict[str, Any] | None = None,
) -> Any:
    url = base_url.rstrip("/") + "/" + path.lstrip("/")

    if query:
        params = {
            key: str(value)
            for key, value in query.items()
            if value is not None and value != ""
        }
        if params:
            url += "?" + urllib.parse.urlencode(params)

    data = None
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
        "User-Agent": "plotora-skill/0.1",
        "X-Plotora-Client": "skill",
    }

    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as error:
        raw = error.read().decode("utf-8")
        try:
            payload: Any = json.loads(raw)
        except json.JSONDecodeError:
            payload = {"error": {"message": raw or error.reason}}
        raise PlotoraApiError(error.code, payload) from error
    except urllib.error.URLError as error:
        raise PlotoraApiError(None, {"error": {"message": str(error.reason)}}) from error


def print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, sort_keys=True))


def task_id_from_generation_response(data: dict[str, Any]) -> str:
    if isinstance(data.get("id"), str):
        return data["id"]

    task_ids = data.get("taskIds")
    if isinstance(task_ids, list) and task_ids and isinstance(task_ids[0], str):
        return task_ids[0]

    raise SystemExit("Generation response did not include a task id.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Call the Plotora Developer API.")
    parser.add_argument(
        "--base-url",
        default=os.environ.get("PLOTORA_BASE_URL", DEFAULT_BASE_URL),
        help="Plotora API base URL. Defaults to PLOTORA_BASE_URL or production.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list-projects")
    subparsers.add_parser("list-models")

    image = subparsers.add_parser("generate-image")
    image.add_argument("--project-id", required=True)
    image.add_argument("--prompt", required=True)
    image.add_argument("--model")
    image.add_argument("--aspect-ratio")
    image.add_argument("--resolution")
    image.add_argument("--quality")
    image.add_argument("--image-count", type=int)
    image.add_argument("--json", help="Additional JSON object merged into payload.")

    video = subparsers.add_parser("generate-video")
    video.add_argument("--project-id", required=True)
    video.add_argument("--prompt", required=True)
    video.add_argument("--audience", required=True)
    video.add_argument("--model")
    video.add_argument("--aspect-ratio")
    video.add_argument("--resolution")
    video.add_argument("--duration-seconds", type=int)
    video.add_argument("--video-count", type=int)
    video.add_argument("--generate-audio", choices=["true", "false"])
    video.add_argument("--json", help="Additional JSON object merged into payload.")

    get_task = subparsers.add_parser("get-task")
    get_task.add_argument("--task-id", required=True)

    wait_task = subparsers.add_parser("wait-task")
    wait_task.add_argument("--task-id", required=True)
    wait_task.add_argument("--interval", type=float, default=5.0)
    wait_task.add_argument("--timeout", type=float, default=300.0)

    usage = subparsers.add_parser("usage")
    usage.add_argument("--days", type=int)
    usage.add_argument("--project-id")
    usage.add_argument("--api-key-id")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    api_key = os.environ.get("PLOTORA_API_KEY")
    if not api_key:
        parser.error("PLOTORA_API_KEY is required in the environment.")

    try:
        if args.command == "list-projects":
            data = request("GET", "/projects", api_key=api_key, base_url=args.base_url)
        elif args.command == "list-models":
            data = request("GET", "/models", api_key=api_key, base_url=args.base_url)
        elif args.command == "generate-image":
            payload = {
                **parse_json_object(args.json),
                **compact_payload(
                    {
                        "projectId": args.project_id,
                        "prompt": args.prompt,
                        "model": args.model,
                        "aspectRatio": args.aspect_ratio,
                        "resolution": args.resolution,
                        "quality": args.quality,
                        "imageCount": args.image_count,
                    }
                ),
            }
            data = request(
                "POST",
                "/images/generations",
                api_key=api_key,
                base_url=args.base_url,
                body=payload,
            )
        elif args.command == "generate-video":
            payload = {
                **parse_json_object(args.json),
                **compact_payload(
                    {
                        "projectId": args.project_id,
                        "prompt": args.prompt,
                        "audience": args.audience,
                        "model": args.model,
                        "aspectRatio": args.aspect_ratio,
                        "resolution": args.resolution,
                        "durationSeconds": args.duration_seconds,
                        "videoCount": args.video_count,
                        "generateAudio": (
                            None
                            if args.generate_audio is None
                            else args.generate_audio == "true"
                        ),
                    }
                ),
            }
            data = request(
                "POST",
                "/videos/generations",
                api_key=api_key,
                base_url=args.base_url,
                body=payload,
            )
        elif args.command == "get-task":
            data = request(
                "GET",
                f"/generation-tasks/{args.task_id}",
                api_key=api_key,
                base_url=args.base_url,
            )
        elif args.command == "wait-task":
            deadline = time.monotonic() + args.timeout
            data = None
            while time.monotonic() <= deadline:
                data = request(
                    "GET",
                    f"/generation-tasks/{args.task_id}",
                    api_key=api_key,
                    base_url=args.base_url,
                )
                if isinstance(data, dict) and data.get("status") in FINAL_STATUSES:
                    break
                time.sleep(args.interval)

            if not isinstance(data, dict) or data.get("status") not in FINAL_STATUSES:
                raise SystemExit(f"Timed out waiting for task {args.task_id}.")
        elif args.command == "usage":
            data = request(
                "GET",
                "/usage",
                api_key=api_key,
                base_url=args.base_url,
                query={
                    "days": args.days,
                    "projectId": args.project_id,
                    "apiKeyId": args.api_key_id,
                },
            )
        else:
            parser.error(f"Unknown command: {args.command}")

        print_json(data)
        return 0
    except PlotoraApiError as error:
        print_json({"status": error.status, **error.payload})
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
