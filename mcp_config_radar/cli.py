"""Command-line interface for MCP Config Radar."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .compare import compare_documents
from .discovery import discover_sources
from .loader import load_sources
from .report import json_report, markdown_report, sarif_report, text_report

_CLIENTS = (
    "antigravity", "claude-code", "claude-code-user", "claude-desktop",
    "codex", "cursor", "vscode", "vscode-user", "gemini", "windsurf", "custom",
)

_DRIFT_CODES = {"MCP201", "MCP301", "MCP403"}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mcp-config-radar",
        description="Compare MCP server configs across AI coding tools with secret-safe reports.",
        epilog="Reports never print command args, environment variable values, or HTTP header values.",
    )
    parser.add_argument(
        "path", nargs="?", default=".",
        help="project directory to scan (default: current directory)",
    )
    parser.add_argument(
        "--config", action="append", default=[], metavar="FILE",
        help="also inspect a specific config file; repeatable",
    )
    parser.add_argument(
        "--user", action="store_true",
        help="also inspect known MCP config files in your user profile",
    )
    parser.add_argument(
        "--expect", metavar="CLIENTS",
        help="comma-separated clients expected to contain every server (for example: cursor,vscode,codex)",
    )
    parser.add_argument(
        "--ignore-server", action="append", default=[], metavar="NAME",
        help="ignore a server name during comparison and diagnostics; repeatable",
    )
    parser.add_argument(
        "--ignore-field", action="append", default=[], metavar="FIELD",
        help="ignore a canonical field during drift comparison (for example: env, args); repeatable",
    )
    parser.add_argument(
        "--no-secret-check", action="store_true",
        help="disable hardcoded secret detection (MCP401)",
    )
    parser.add_argument(
        "--format", choices=("text", "json", "sarif", "markdown"), default="text",
        help="report format (default: text)",
    )
    parser.add_argument(
        "--fail-on", choices=("drift", "any", "never"), default="drift",
        help="exit 1 on drift/missing/conflict ('drift'), on any finding ('any'), or never ('never')",
    )
    parser.add_argument("--version", action="version", version=f"mcp-config-radar {__version__}")
    return parser


def _expected_clients(value: str | None, parser: argparse.ArgumentParser) -> set[str] | None:
    if value is None:
        return None
    clients = {item.strip().casefold() for item in value.split(",") if item.strip()}
    unknown = sorted(clients - set(_CLIENTS))
    if not clients or unknown:
        parser.error("--expect requires known client names; supported: " + ", ".join(_CLIENTS))
    return clients


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    root = Path(args.path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        parser.error(f"scan path is not a directory: {args.path}")

    expected = _expected_clients(args.expect, parser)
    explicit = [Path(value) for value in args.config]
    sources = discover_sources(root, include_user=args.user, explicit=explicit)
    result = load_sources(sources, root)
    findings = compare_documents(
        result.documents,
        expected_clients=expected,
        ignore_servers=set(args.ignore_server),
        ignore_fields=set(args.ignore_field),
        check_secrets=not args.no_secret_check,
    )

    if args.format == "json":
        output = json_report(result, findings)
    elif args.format == "sarif":
        output = sarif_report(result, findings)
    elif args.format == "markdown":
        output = markdown_report(result, findings)
    else:
        output = text_report(result, findings)
    print(output)

    if result.errors:
        return 2
    if args.fail_on == "any" and findings:
        return 1
    if args.fail_on == "drift" and any(item.code in _DRIFT_CODES for item in findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
