"""Normalize server entries, diagnose hygiene issues, and report configuration drift."""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Any
from urllib.parse import parse_qs, urlsplit

from .models import ConfigDocument, Finding

_CLIENT_FAMILY = {
    "claude-code-user": "claude-code",
    "vscode-user": "vscode",
}

_SENSITIVE_KEY_TOKENS = {
    "token", "secret", "password", "passwd", "apikey", "api_key",
    "access_key", "secret_key", "private_key", "auth", "authorization",
    "credential", "credentials", "bearer", "cookie", "pat",
}

_TOKEN_PREFIXES = (
    "ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_",
    "sk-proj-", "sk-ant-", "xoxb-", "xoxp-", "xoxa-",
    "AIza", "AKIA", "ASIA",
)

_PLACEHOLDER_PREFIXES = (
    "your_", "replace_", "change_", "changeme", "todo",
    "placeholder", "example", "dummy", "test_", "xxx", "***",
)

_ENV_REF_RE = re.compile(r"^\$\{[^}]+\}$|^\$[A-Za-z_][A-Za-z0-9_]*$|^<[^>]+>$|^\{\{[^}]+\}\}$")
_KEY_SPLIT_RE = re.compile(r"[^a-z0-9]+")
_AUTH_SCHEME_RE = re.compile(r"^(?:bearer|basic|token)\s+(.+)$", re.IGNORECASE)


def _client_family(client: str) -> str:
    return _CLIENT_FAMILY.get(client, client)


def _server_url(server: dict[str, Any]) -> Any:
    for key in ("url", "serverUrl", "httpUrl"):
        if key in server:
            return server[key]
    return None


def _server_headers(server: dict[str, Any]) -> Any:
    if "headers" in server:
        return server["headers"]
    if "http_headers" in server:
        return server["http_headers"]
    return {}


def _transport(server: dict[str, Any]) -> str:
    value = server.get("type", server.get("transport", server.get("transportType")))
    if isinstance(value, str) and value.strip():
        normalized = value.casefold().replace("streamable-http", "http")
        return "http" if normalized == "streamable http" else normalized
    if isinstance(server.get("command"), str):
        return "stdio"
    if isinstance(_server_url(server), str):
        return "http"
    return "unknown"


def _enabled(server: dict[str, Any]) -> bool:
    if server.get("disabled") is True:
        return False
    return server.get("enabled") is not False


def _canonical(server: dict[str, Any]) -> dict[str, Any]:
    """Return comparison values in memory; reporters must never render values."""
    args = server.get("args", [])
    if not isinstance(args, list):
        args = [args]
    env = server.get("env", {})
    if not isinstance(env, dict):
        env = {"<invalid-env-shape>": type(env).__name__}
    headers = _server_headers(server)
    if not isinstance(headers, dict):
        headers = {"<invalid-headers-shape>": type(headers).__name__}
    env_headers = server.get("env_http_headers", {})
    if not isinstance(env_headers, dict):
        env_headers = {"<invalid-env-headers-shape>": type(env_headers).__name__}
    return {
        "transport": _transport(server),
        "command": server.get("command"),
        "args": args,
        "cwd": server.get("cwd"),
        "url": _server_url(server),
        "enabled": _enabled(server),
        "env": env,
        "headers": headers,
        "env_http_headers": env_headers,
    }


def _is_sensitive_key(key: str) -> bool:
    lowered = key.casefold()
    if lowered in _SENSITIVE_KEY_TOKENS:
        return True
    parts = [part for part in _KEY_SPLIT_RE.split(lowered) if part]
    if any(part in _SENSITIVE_KEY_TOKENS for part in parts):
        return True
    return any(joined in _SENSITIVE_KEY_TOKENS for joined in ("".join(parts), "_".join(parts)))


def _is_placeholder(value: str) -> bool:
    stripped = value.strip()
    if not stripped:
        return True
    match = _AUTH_SCHEME_RE.match(stripped)
    if match:
        stripped = match.group(1).strip()
    if _ENV_REF_RE.match(stripped):
        return True
    lowered = stripped.casefold()
    if lowered.startswith(_PLACEHOLDER_PREFIXES):
        return True
    return set(stripped) <= {"x", "X", "*"}


def _has_token_prefix(value: str) -> bool:
    stripped = value.strip()
    match = _AUTH_SCHEME_RE.match(stripped)
    if match:
        stripped = match.group(1).strip()
    if stripped.startswith(_TOKEN_PREFIXES):
        return True
    return stripped.startswith("sk-") and len(stripped) >= 16 and " " not in stripped


def _secret_locations(server: dict[str, Any]) -> list[str]:
    """Return field locations that appear to hold hardcoded secrets, never values."""
    locations: list[str] = []

    env = server.get("env")
    if isinstance(env, dict):
        for key, value in sorted(env.items()):
            if isinstance(value, str) and value.strip() and (
                _has_token_prefix(value) or (_is_sensitive_key(key) and not _is_placeholder(value))
            ):
                locations.append(f"env.{key}")

    headers = _server_headers(server)
    if isinstance(headers, dict):
        for key, value in sorted(headers.items()):
            if isinstance(value, str) and value.strip() and (
                _has_token_prefix(value) or (_is_sensitive_key(key) and not _is_placeholder(value))
            ):
                locations.append(f"headers.{key}")

    url = _server_url(server)
    if isinstance(url, str) and url.strip():
        try:
            parsed = urlsplit(url)
            if parsed.password and not _is_placeholder(parsed.password):
                locations.append("url")
            elif parsed.query:
                for qkey, qvals in parse_qs(parsed.query).items():
                    if any(
                        _has_token_prefix(v) or (_is_sensitive_key(qkey) and not _is_placeholder(v))
                        for v in qvals
                    ):
                        locations.append("url")
                        break
        except ValueError:
            pass

    args = server.get("args")
    if isinstance(args, list):
        for idx, item in enumerate(args):
            if not isinstance(item, str):
                continue
            if _has_token_prefix(item):
                locations.append(f"args[{idx}]")
                continue
            if "=" in item and item.startswith("-"):
                flag, val = item.split("=", 1)
                if _is_sensitive_key(flag.lstrip("-")) and not _is_placeholder(val):
                    locations.append(f"args[{idx}]")
                    continue
            if idx > 0 and isinstance(args[idx - 1], str) and args[idx - 1].startswith("-"):
                prev_flag = args[idx - 1].lstrip("-")
                if _is_sensitive_key(prev_flag) and not item.startswith("-") and not _is_placeholder(item):
                    locations.append(f"args[{idx}]")

    return locations


def _incomplete_issues(server: dict[str, Any]) -> list[str]:
    """Check structural completeness of a server entry without reading secret values."""
    issues: list[str] = []
    args = server.get("args")
    if args is not None and (not isinstance(args, list) or any(not isinstance(item, str) for item in args)):
        issues.append("args")

    env = server.get("env")
    if env is not None and not isinstance(env, dict):
        issues.append("env")

    for header_key in ("headers", "http_headers", "env_http_headers"):
        val = server.get(header_key)
        if val is not None and not isinstance(val, dict):
            issues.append(header_key)

    cmd = server.get("command")
    url = _server_url(server)
    has_cmd = isinstance(cmd, str) and bool(cmd.strip())
    has_url = isinstance(url, str) and bool(url.strip())
    transport = _transport(server)

    if cmd is not None and not isinstance(cmd, str):
        issues.append("command")
    if url is not None and not isinstance(url, str):
        issues.append("url")

    if has_cmd and has_url:
        issues.extend(["command", "url"])
    elif transport == "stdio" and not has_cmd:
        issues.append("command")
    elif transport in {"http", "sse", "websocket", "ws"} and not has_url:
        issues.append("url")
    elif transport == "unknown":
        issues.append("transport")

    # Preserve order while deduplicating
    return list(dict.fromkeys(issues))


def compare_documents(
    documents: list[ConfigDocument],
    expected_clients: set[str] | None = None,
    ignore_servers: set[str] | None = None,
    ignore_fields: set[str] | None = None,
    check_secrets: bool = True,
) -> list[Finding]:
    """Find drift, missing expected clients, and hygiene issues across config documents."""
    ignored_servers = {name.casefold() for name in (ignore_servers or set())}
    ignored_fields = set(ignore_fields or set())

    by_name: dict[str, list[tuple[ConfigDocument, dict[str, Any]]]] = defaultdict(list)
    for document in documents:
        for name, definition in document.servers.items():
            if name.casefold() in ignored_servers:
                continue
            by_name[name].append((document, definition))

    findings: list[Finding] = []
    for name in sorted(by_name, key=str.casefold):
        entries = by_name[name]
        by_client: dict[str, list[ConfigDocument]] = defaultdict(list)
        for document, definition in entries:
            by_client[document.source.client].append(document)
            by_client[_client_family(document.source.client)].append(document)

            if check_secrets:
                secret_fields = _secret_locations(definition)
                if secret_fields:
                    path = document.source.display_path
                    findings.append(Finding(
                        code="MCP401",
                        severity="warning",
                        message=(
                            f"server {name!r} in {path} may contain hardcoded secret(s) "
                            f"in {', '.join(secret_fields)}"
                        ),
                        paths=(path,),
                        server=name,
                        fields=tuple(secret_fields),
                    ))

            incomplete = _incomplete_issues(definition)
            if incomplete:
                path = document.source.display_path
                findings.append(Finding(
                    code="MCP402",
                    severity="warning",
                    message=(
                        f"server {name!r} in {path} has incomplete or invalid field(s): "
                        f"{', '.join(incomplete)}"
                    ),
                    paths=(path,),
                    server=name,
                    fields=tuple(incomplete),
                ))

        if expected_clients:
            present_clients = set(by_client)
            absent = sorted(expected_clients - present_clients)
            if absent:
                paths = tuple(sorted({document.source.display_path for document, _ in entries}))
                findings.append(Finding(
                    code="MCP301",
                    severity="warning",
                    message=f"server {name!r} is missing from expected client(s): {', '.join(absent)}",
                    paths=paths,
                    server=name,
                    fields=tuple(absent),
                ))

        if len(entries) < 2:
            continue
        for index, (baseline_doc, baseline_server) in enumerate(entries):
            baseline = _canonical(baseline_server)
            for other_doc, other_server in entries[index + 1:]:
                current = _canonical(other_server)
                differing = tuple(
                    key for key in baseline
                    if key not in ignored_fields and baseline[key] != current[key]
                )
                if not differing:
                    continue
                paths = (baseline_doc.source.display_path, other_doc.source.display_path)
                same_family = (
                    _client_family(baseline_doc.source.client)
                    == _client_family(other_doc.source.client)
                )
                if same_family:
                    findings.append(Finding(
                        code="MCP403",
                        severity="warning",
                        message=(
                            f"server {name!r} has conflicting {_client_family(baseline_doc.source.client)} "
                            f"definitions between {paths[0]} and {paths[1]}"
                        ),
                        paths=paths,
                        server=name,
                        fields=differing,
                    ))
                else:
                    findings.append(Finding(
                        code="MCP201",
                        severity="warning",
                        message=f"server {name!r} differs between {paths[0]} and {paths[1]}",
                        paths=paths,
                        server=name,
                        fields=differing,
                    ))
    return findings
