"""Command-line interface for TokenZero."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import compact_repeated_lines, select_json_paths, token_count


def _read(path: str | None) -> str:
    return Path(path).read_text(encoding="utf-8") if path else sys.stdin.read()


def main() -> None:
    parser = argparse.ArgumentParser(prog="tokenzero", description="Deterministic context filters; inspect output before using it.")
    commands = parser.add_subparsers(dest="command", required=True)
    compact = commands.add_parser("compact", help="collapse adjacent repeated lines with explicit count markers")
    compact.add_argument("file", nargs="?")
    pick = commands.add_parser("pick-json", help="select explicit dotted paths from a JSON object")
    pick.add_argument("paths", nargs="+", help="example: model messages.0.content")
    pick.add_argument("--file")
    measure = commands.add_parser("measure", help="count bytes and optionally tokenizer tokens")
    measure.add_argument("file", nargs="?")
    measure.add_argument("--encoding", default="cl100k_base")
    args = parser.parse_args()
    try:
        if args.command == "compact":
            source = _read(args.file)
            result = compact_repeated_lines(source)
            sys.stdout.write(result)
            print(json.dumps({"input_bytes": len(source.encode()), "output_bytes": len(result.encode()), "transform": "adjacent_exact_line_runs"}), file=sys.stderr)
        elif args.command == "pick-json":
            source = _read(args.file)
            result = select_json_paths(source, args.paths)
            sys.stdout.write(result)
            print(json.dumps({"input_bytes": len(source.encode()), "output_bytes": len(result.encode()), "selected_paths": args.paths}), file=sys.stderr)
        else:
            source = _read(args.file)
            record = {"bytes": len(source.encode()), "characters": len(source)}
            try:
                record["tokens"] = token_count(source, args.encoding)
                record["encoding"] = args.encoding
            except RuntimeError as exc:
                record["token_count_status"] = str(exc)
            print(json.dumps(record, indent=2))
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"tokenzero: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
