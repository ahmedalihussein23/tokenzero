"""Deterministic transforms for repetitive logs and structured JSON context."""

from __future__ import annotations

import json
from typing import Any


def compact_repeated_lines(text: str) -> str:
    """Collapse adjacent identical lines and retain an explicit repeat count.

    The marker preserves the number of occurrences, but the transform is not
    byte-for-byte reversible when line endings differ or downstream tools treat
    the marker as source data. It is intended for human/agent context only.
    """
    lines = text.splitlines(keepends=True)
    if not lines:
        return text
    out: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        end = index + 1
        while end < len(lines) and lines[end] == line:
            end += 1
        out.append(line)
        count = end - index - 1
        if count:
            ending = "\r\n" if line.endswith("\r\n") else "\r" if line.endswith("\r") else "\n" if line.endswith("\n") else ""
            out.append(f"[TOKENZERO: previous line repeated {count} more time{'s' if count != 1 else ''}]{ending}")
        index = end
    return "".join(out)


def select_json_paths(source: str, paths: list[str]) -> str:
    """Keep only explicitly selected dotted object paths from a JSON object."""
    if not paths:
        raise ValueError("at least one path is required")
    try:
        value = json.loads(source)
    except json.JSONDecodeError as exc:
        raise ValueError(f"input is not valid JSON: {exc.msg}") from exc
    if not isinstance(value, dict):
        raise ValueError("JSON path selection requires an object at the root")

    selected: dict[str, Any] = {}
    for path in paths:
        parts = path.split(".")
        if any(not part for part in parts):
            raise ValueError(f"invalid path: {path!r}")
        current: Any = value
        for part in parts:
            if not isinstance(current, dict) or part not in current:
                raise ValueError(f"path not found: {path}")
            current = current[part]
        target = selected
        for part in parts[:-1]:
            existing = target.setdefault(part, {})
            if not isinstance(existing, dict):
                raise ValueError(f"conflicting paths near: {path}")
            target = existing
        if parts[-1] in target and target[parts[-1]] != current:
            raise ValueError(f"conflicting selected values at: {path}")
        target[parts[-1]] = current
    return json.dumps(selected, ensure_ascii=False, indent=2) + "\n"


def token_count(text: str, encoding_name: str = "cl100k_base") -> int:
    """Count tokens with tiktoken; raise a clear optional-dependency error."""
    try:
        import tiktoken
    except ImportError as exc:
        raise RuntimeError("token counting requires the optional dependency: pip install 'tokenzero[tokens]'") from exc
    try:
        encoding = tiktoken.get_encoding(encoding_name)
    except Exception as exc:
        raise ValueError(f"unknown tokenizer encoding: {encoding_name}") from exc
    return len(encoding.encode(text))
