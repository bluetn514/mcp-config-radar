"""Load MCP server maps from JSON, JSONC, and Codex TOML config files."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any

from .models import ConfigDocument, ConfigSource, Finding, ScanResult

_SHARED_SETTINGS_FILES = {"settings.json", ".claude.json", "config.toml"}


class DuplicateKeyError(ValueError):
    pass


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate key {key!r}")
        result[key] = value
    return result


def _strip_jsonc(text: str) -> str:
    """Remove // line comments, /* */ block comments, and trailing commas outside strings."""
    out: list[str] = []
    n = len(text)
    i = 0
    in_string = False

    while i < n:
        ch = text[i]
        if in_string:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue

        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue

        if ch == "/" and i + 1 < n:
            nxt = text[i + 1]
            if nxt == "/":
                i += 2
                while i < n and text[i] != "\n":
                    i += 1
                continue
            if nxt == "*":
                i += 2
                while i < n:
                    if text[i] == "\n":
                        out.append("\n")
                    if text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                        i += 2
                        break
                    i += 1
                continue

        out.append(ch)
        i += 1

    no_comments = "".join(out)
    cleaned: list[str] = []
    m = len(no_comments)
    i = 0
    in_string = False

    while i < m:
        ch = no_comments[i]
        if in_string:
            cleaned.append(ch)
            if ch == "\\" and i + 1 < m:
                cleaned.append(no_comments[i + 1])
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue

        if ch == '"':
            in_string = True
            cleaned.append(ch)
            i += 1
            continue

        if ch == ",":
            j = i + 1
            while j < m and no_comments[j] in " \t\r\n":
                j += 1
            if j < m and no_comments[j] in "}]":
                i += 1
                continue

        cleaned.append(ch)
        i += 1

    return "".join(cleaned)


def _server_map(data: Any, source: ConfigSource) -> dict[str, dict[str, Any]]:
    if not isinstance(data, dict):
        raise ValueError("the config root must be an object")

    client = source.client
    candidate_keys = ["mcp_servers"] if client == "codex" else []
    if client in {"vscode", "vscode-user"}:
        candidate_keys.extend(["servers", "mcpServers", "mcp_servers"])
    else:
        candidate_keys.extend(["mcpServers", "mcp_servers", "servers"])

    raw_servers = next((data[key] for key in candidate_keys if key in data), None)
    if raw_servers is None:
        if source.scope != "explicit" and source.path.name.casefold() in _SHARED_SETTINGS_FILES:
            return {}
        expected = " or ".join(f"{key!r}" for key in candidate_keys)
        raise ValueError(f"no MCP server map found (expected {expected})")
    if not isinstance(raw_servers, dict):
        raise ValueError("the MCP server map must be an object/table")

    servers: dict[str, dict[str, Any]] = {}
    for name, definition in raw_servers.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("server names must be non-empty strings")
        if not isinstance(definition, dict):
            raise ValueError(f"server {name!r} must be an object/table")
        servers[name] = definition
    return servers


def load_sources(sources: list[ConfigSource], root: Path) -> ScanResult:
    result = ScanResult(root=root)
    for source in sources:
        try:
            raw = source.path.read_bytes()
            text = raw.decode("utf-8-sig")
            if source.path.suffix.casefold() == ".toml":
                data = tomllib.loads(text)
            else:
                data = json.loads(_strip_jsonc(text), object_pairs_hook=_unique_object)
            servers = _server_map(data, source)
            result.documents.append(ConfigDocument(source=source, servers=servers))
        except (
            OSError,
            UnicodeError,
            json.JSONDecodeError,
            tomllib.TOMLDecodeError,
            DuplicateKeyError,
            ValueError,
        ) as exc:
            result.errors.append(Finding(
                code="MCP001",
                severity="error",
                message=f"{source.display_path}: {type(exc).__name__}: {exc}",
                paths=(source.display_path,),
            ))
    return result
