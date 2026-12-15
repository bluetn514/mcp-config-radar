"""Tests for drift comparison, expected clients, conflicts, and hygiene diagnostics."""

from __future__ import annotations

from pathlib import Path

from mcp_config_radar.compare import compare_documents
from mcp_config_radar.models import ConfigDocument, ConfigSource


def _doc(tmp_path: Path, client: str, rel: str, servers: dict, scope: str = "project") -> ConfigDocument:
    return ConfigDocument(
        source=ConfigSource(client=client, path=tmp_path / rel, root=tmp_path, scope=scope),
        servers=servers,
    )


def test_cross_client_drift_and_schema_aliases(tmp_path: Path) -> None:
    # Antigravity serverUrl vs Cursor url with identical values -> no drift
    antigravity = _doc(tmp_path, "antigravity", ".agents/mcp_config.json", {
        "remote": {"serverUrl": "https://mcp.example.com/sse", "headers": {"X-Mode": "read"}},
    })
    cursor = _doc(tmp_path, "cursor", ".cursor/mcp.json", {
        "remote": {"type": "http", "url": "https://mcp.example.com/sse", "headers": {"X-Mode": "read"}},
    })
    assert compare_documents([antigravity, cursor]) == []

    # Different args -> MCP201 drift
    vscode = _doc(tmp_path, "vscode", ".vscode/mcp.json", {
        "remote": {"url": "https://mcp.example.com/mcp", "headers": {"X-Mode": "write"}},
    })
    findings = compare_documents([antigravity, vscode])
    assert len(findings) == 1
    assert findings[0].code == "MCP201"
    assert findings[0].fields == ("url", "headers")


def test_expected_clients_and_same_client_scope_conflict(tmp_path: Path) -> None:
    proj_cursor = _doc(tmp_path, "cursor", ".cursor/mcp.json", {
        "github": {"command": "npx", "args": ["-y", "pkg@1"]},
    })
    user_cursor = _doc(tmp_path, "cursor", "home/.cursor/mcp.json", {
        "github": {"command": "npx", "args": ["-y", "pkg@2"]},
    }, scope="user")

    findings = compare_documents([proj_cursor, user_cursor], expected_clients={"cursor", "codex"})
    codes = {f.code for f in findings}
    assert "MCP301" in codes
    assert "MCP403" in codes
    assert "MCP201" not in codes


def test_vscode_user_satisfies_expected_vscode(tmp_path: Path) -> None:
    doc = _doc(tmp_path, "vscode-user", "Code/User/mcp.json", {
        "github": {"command": "npx", "args": ["-y", "pkg"]},
    }, scope="user")
    findings = compare_documents([doc], expected_clients={"vscode"})
    assert findings == []


def test_ignore_server_and_ignore_field(tmp_path: Path) -> None:
    d1 = _doc(tmp_path, "cursor", ".cursor/mcp.json", {
        "github": {"command": "npx", "args": ["a"], "env": {"TOKEN": "${A}"}},
        "local": {"command": "python"},
    })
    d2 = _doc(tmp_path, "vscode", ".vscode/mcp.json", {
        "github": {"command": "npx", "args": ["b"], "env": {"TOKEN": "${B}"}},
        "local": {"command": "python3"},
    })

    findings = compare_documents(
        [d1, d2],
        ignore_servers={"local"},
        ignore_fields={"args", "env"},
    )
    assert findings == []


def test_mcp401_secret_detection_allows_placeholders_and_flags_literals(tmp_path: Path) -> None:
    safe_doc = _doc(tmp_path, "cursor", ".cursor/mcp.json", {
        "github": {
            "command": "npx",
            "args": ["--api-key", "${API_KEY}"],
            "env": {
                "GITHUB_TOKEN": "${env:GITHUB_TOKEN}",
                "OPENAI_API_KEY": "$OPENAI_API_KEY",
                "SLACK_TOKEN": "<your-slack-token>",
                "PLACEHOLDER_KEY": "YOUR_API_KEY_HERE",
            },
            "headers": {"Authorization": "Bearer ${TOKEN}"},
        },
    })
    assert compare_documents([safe_doc]) == []

    risky_doc = _doc(tmp_path, "cursor", ".cursor/mcp.json", {
        "leaky": {
            "url": "https://user:realpass123@mcp.example.com/sse?api_key=real_literal_key",
            "env": {"GITHUB_TOKEN": "ghp_1234567890abcdef1234567890abcdef"},
            "headers": {"Authorization": "Bearer real_static_bearer_token_value"},
        },
        "cli-secret": {
            "command": "node",
            "args": ["server.js", "--api-key", "super_secret_literal_value"],
        },
    })
    findings = compare_documents([risky_doc])
    secret_findings = [f for f in findings if f.code == "MCP401"]
    assert len(secret_findings) == 2
    assert secret_findings[0].fields == ("args[2]",)
    assert secret_findings[1].fields == ("env.GITHUB_TOKEN", "headers.Authorization", "url")


def test_mcp402_incomplete_server_definitions(tmp_path: Path) -> None:
    doc = _doc(tmp_path, "cursor", ".cursor/mcp.json", {
        "no_endpoint": {"env": {"FOO": "bar"}},
        "both_endpoints": {"command": "npx", "url": "https://example.com/mcp"},
        "bad_args": {"command": "npx", "args": "not-a-list"},
        "http_missing_url": {"type": "http"},
    })
    findings = compare_documents([doc])
    by_server = {f.server: f for f in findings if f.code == "MCP402"}
    assert set(by_server) == {"no_endpoint", "both_endpoints", "bad_args", "http_missing_url"}
    assert "transport" in by_server["no_endpoint"].fields
    assert "command" in by_server["both_endpoints"].fields
    assert "url" in by_server["both_endpoints"].fields
    assert "args" in by_server["bad_args"].fields
    assert "url" in by_server["http_missing_url"].fields
