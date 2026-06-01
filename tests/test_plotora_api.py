from __future__ import annotations

import importlib.util
import io
import json
import os
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plotora" / "scripts" / "plotora_api.py"
SPEC = importlib.util.spec_from_file_location("plotora_api", SCRIPT)
plotora_api = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(plotora_api)


class Response:
    def __init__(self, payload: dict[str, object]):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


class PlotoraApiTests(unittest.TestCase):
    def test_compact_payload_keeps_false_and_zero(self) -> None:
        self.assertEqual(
            plotora_api.compact_payload({"a": None, "b": False, "c": 0, "d": ""}),
            {"b": False, "c": 0, "d": ""},
        )

    def test_parse_json_object_requires_object(self) -> None:
        self.assertEqual(plotora_api.parse_json_object('{"quality":"high"}'), {"quality": "high"})

        with self.assertRaises(SystemExit):
            plotora_api.parse_json_object('["not", "object"]')

    @mock.patch("urllib.request.urlopen")
    def test_request_adds_auth_client_headers_body_and_query(self, urlopen) -> None:
        urlopen.return_value = Response({"ok": True})

        result = plotora_api.request(
            "POST",
            "/images/generations",
            api_key="plora_sk_test",
            base_url="https://plotora.ai/api/v1/",
            body={"prompt": "hello"},
            query={"days": 30, "empty": ""},
        )

        self.assertEqual(result, {"ok": True})
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "https://plotora.ai/api/v1/images/generations?days=30")
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.headers["Authorization"], "Bearer plora_sk_test")
        self.assertEqual(request.headers["X-plotora-client"], "skill")
        self.assertEqual(request.headers["Content-type"], "application/json")
        self.assertEqual(json.loads(request.data.decode("utf-8")), {"prompt": "hello"})

    @mock.patch("urllib.request.urlopen")
    def test_request_raises_structured_api_error(self, urlopen) -> None:
        body = json.dumps({"error": {"code": "scope_denied"}}).encode("utf-8")
        http_error = urllib.error.HTTPError(
            url="https://plotora.ai/api/v1/models",
            code=403,
            msg="Forbidden",
            hdrs={},
            fp=io.BytesIO(body),
        )
        urlopen.side_effect = http_error

        try:
            with self.assertRaises(plotora_api.PlotoraApiError) as raised:
                plotora_api.request(
                    "GET",
                    "/models",
                    api_key="plora_sk_test",
                    base_url="https://plotora.ai/api/v1",
                )
        finally:
            http_error.close()

        self.assertEqual(raised.exception.status, 403)
        self.assertEqual(raised.exception.payload["error"]["code"], "scope_denied")

    @mock.patch.dict(os.environ, {"PLOTORA_API_KEY": "plora_sk_test"}, clear=True)
    @mock.patch.object(sys, "argv", ["plotora_api.py", "--base-url", "https://example.test/api/v1", "generate-video", "--project-id", "project-1", "--prompt", "ad", "--audience", "runners", "--generate-audio", "false"])
    @mock.patch.object(plotora_api, "request")
    @mock.patch.object(plotora_api, "print_json")
    def test_main_builds_video_payload(self, print_json, request) -> None:
        request.return_value = {"id": "task-1"}

        self.assertEqual(plotora_api.main(), 0)

        kwargs = request.call_args.kwargs
        self.assertEqual(kwargs["body"]["projectId"], "project-1")
        self.assertEqual(kwargs["body"]["generateAudio"], False)
        print_json.assert_called_once_with({"id": "task-1"})

    @mock.patch.dict(os.environ, {"PLOTORA_API_KEY": "plora_sk_test"}, clear=True)
    @mock.patch.object(sys, "argv", ["plotora_api.py", "--base-url", "https://example.test/api/v1", "wait-task", "--task-id", "task-1", "--interval", "0", "--timeout", "1"])
    @mock.patch.object(plotora_api, "request")
    @mock.patch.object(plotora_api, "print_json")
    def test_wait_task_stops_on_completed(self, print_json, request) -> None:
        request.side_effect = [
            {"id": "task-1", "status": "queued"},
            {"id": "task-1", "status": "completed"},
        ]

        self.assertEqual(plotora_api.main(), 0)
        self.assertEqual(request.call_count, 2)
        print_json.assert_called_once_with({"id": "task-1", "status": "completed"})


if __name__ == "__main__":
    unittest.main()
