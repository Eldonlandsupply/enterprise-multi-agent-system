#!/usr/bin/env python3
"""Validate GitHub Actions workflows for YAML syntax and least-privilege defaults."""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

WORKFLOW_DIR = Path(__file__).resolve().parents[1] / ".github" / "workflows"
REQUIRED_TOP_LEVEL = ("name", "jobs")


def _load(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a mapping")
    return data


def _uses_are_pinned(node: object, path: Path, trail: str) -> list[str]:
    errors: list[str] = []
    if isinstance(node, dict):
        uses = node.get("uses")
        if isinstance(uses, str) and not uses.startswith("./"):
            if "@" not in uses:
                errors.append(f"{path}: {trail} action is not pinned: {uses}")
            else:
                ref = uses.rsplit("@", 1)[1]
                if len(ref) != 40 or any(ch not in "0123456789abcdef" for ch in ref):
                    errors.append(
                        f"{path}: {trail} action must use a 40-character commit SHA: {uses}"
                    )
        for key, value in node.items():
            errors.extend(_uses_are_pinned(value, path, f"{trail}.{key}"))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            errors.extend(_uses_are_pinned(value, path, f"{trail}[{index}]"))
    return errors


def validate_workflow(path: Path) -> list[str]:
    errors: list[str] = []
    data = _load(path)
    missing = [field for field in REQUIRED_TOP_LEVEL if field not in data]
    if missing:
        errors.append(f"{path}: missing {', '.join(missing)}")
    # PyYAML 1.1 treats the GitHub Actions key `on` as boolean true.
    if "on" not in data and True not in data:
        errors.append(f"{path}: missing on")
    permissions = data.get("permissions")
    if not isinstance(permissions, dict) or permissions.get("contents") != "read":
        errors.append(f"{path}: default permissions must include contents: read")
    jobs = data.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        errors.append(f"{path}: jobs must be a non-empty mapping")
    errors.extend(_uses_are_pinned(data, path, "workflow"))
    return errors


def main() -> int:
    if not WORKFLOW_DIR.is_dir():
        print(f"Missing workflow directory: {WORKFLOW_DIR}")
        return 1
    errors: list[str] = []
    paths = sorted(WORKFLOW_DIR.glob("*.yml")) + sorted(WORKFLOW_DIR.glob("*.yaml"))
    if not paths:
        print(f"No workflows found in {WORKFLOW_DIR}")
        return 1
    for path in paths:
        try:
            errors.extend(validate_workflow(path))
        except (OSError, ValueError, yaml.YAMLError) as exc:
            errors.append(f"{path}: {exc}")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"Validated {len(paths)} workflow files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
