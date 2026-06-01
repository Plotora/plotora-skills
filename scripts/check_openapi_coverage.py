#!/usr/bin/env python3
"""Check that the Plotora skill reference covers the core OpenAPI contract.

This intentionally uses string checks instead of a YAML dependency so it can run
in lightweight CI environments. Pass the OpenAPI file from the Plotora app repo:

  python3 scripts/check_openapi_coverage.py \
    --openapi ../Plotora/docs/openapi/developer-api.yaml
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


EXPECTED_OPENAPI_PATHS = [
    "/projects:",
    "/models:",
    "/usage:",
    "/images/generations:",
    "/videos/generations:",
    "/generation-tasks/{taskId}:",
]

EXPECTED_REFERENCE_ENDPOINTS = [
    "GET /projects",
    "GET /models",
    "GET /usage",
    "POST /images/generations",
    "POST /videos/generations",
    "GET /generation-tasks/{taskId}",
]

EXPECTED_SCOPES = [
    "projects:read",
    "models:read",
    "usage:read",
    "image:generate",
    "video:generate",
    "tasks:read",
]


def missing_needles(text: str, needles: list[str]) -> list[str]:
    return [needle for needle in needles if needle not in text]


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Plotora skill API coverage.")
    parser.add_argument("--openapi", required=True, type=Path)
    parser.add_argument(
        "--reference",
        default=Path("plotora/references/developer-api.md"),
        type=Path,
    )
    args = parser.parse_args()

    openapi_text = args.openapi.read_text(encoding="utf-8")
    reference_text = args.reference.read_text(encoding="utf-8")

    errors: list[str] = []
    for missing in missing_needles(openapi_text, EXPECTED_OPENAPI_PATHS):
        errors.append(f"OpenAPI is missing expected path marker: {missing}")
    for missing in missing_needles(openapi_text, EXPECTED_SCOPES):
        errors.append(f"OpenAPI is missing expected scope: {missing}")
    for missing in missing_needles(reference_text, EXPECTED_REFERENCE_ENDPOINTS):
        errors.append(f"Skill reference is missing endpoint: {missing}")
    for missing in missing_needles(reference_text, EXPECTED_SCOPES):
        errors.append(f"Skill reference is missing scope: {missing}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print("OpenAPI coverage check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
