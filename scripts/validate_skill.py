#!/usr/bin/env python3
"""Validate the minimal Codex skill structure without third-party packages."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    if not lines or lines[0] != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter.")

    try:
        end = lines[1:].index("---") + 1
    except ValueError as exc:
        raise ValueError("SKILL.md frontmatter must be closed with ---.") from exc

    data: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(f"Invalid frontmatter line: {line}")
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")

    return data


def validate_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"

    if not skill_dir.is_dir():
        return [f"{skill_dir} is not a directory."]

    if not skill_md.is_file():
        return ["SKILL.md is required."]

    try:
        metadata = parse_frontmatter(skill_md)
    except ValueError as error:
        return [str(error)]

    name = metadata.get("name", "")
    description = metadata.get("description", "")

    if not name:
        errors.append("frontmatter.name is required.")
    elif not NAME_RE.match(name):
        errors.append("frontmatter.name must use lowercase letters, digits, and hyphens.")

    if name and skill_dir.name != name:
        errors.append("skill directory name must match frontmatter.name.")

    if not description:
        errors.append("frontmatter.description is required.")
    elif "TODO" in description:
        errors.append("frontmatter.description must not contain TODO.")

    body = skill_md.read_text(encoding="utf-8")
    if "TODO" in body:
        errors.append("SKILL.md must not contain TODO.")

    openai_yaml = skill_dir / "agents" / "openai.yaml"
    if openai_yaml.exists():
        text = openai_yaml.read_text(encoding="utf-8")
        for required in ("display_name:", "short_description:", "default_prompt:"):
            if required not in text:
                errors.append(f"agents/openai.yaml missing {required}")
        if f"${name}" not in text:
            errors.append("agents/openai.yaml default_prompt should mention the skill.")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Codex skill folder.")
    parser.add_argument("skill_dir", type=Path)
    args = parser.parse_args()

    errors = validate_skill(args.skill_dir)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"Skill is valid: {args.skill_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
