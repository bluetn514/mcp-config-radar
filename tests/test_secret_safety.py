"""Security regression tests verifying canary secrets never leak into any output."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from mcp_config_radar.cli import main

CANARY_SECRETS = [
    "ghp_CANARY_GITHUB_SECRET_VALUE_987654",
    "sk-CANARY_OPENAI_KEY_1234567890abcdef",
    "CANARY_BEARER_SECRET_TOKEN_XYZ",
    "CANARY_CLI_ARG_PASSWORD_42",
    "CANARY_URL_PASSWORD_99",
    "CANARY_QUERY_SECRET_77",
    "CANARY_TOML_HEADER_SECRET_88",
]


@pytest.mark.parametrize("fmt", ["text", "json", "sarif", "markdown"])
def test_canary_secrets_never_appear_in_reports(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    fmt: str,
) -> None:
    (tmp_path / ".mcp.json").write_text(
        json.dumps({
            "mcpServers": {
                "github": {
                    "command": "npx",
                    "args": ["-y", "server-github", "--password", CANARY_SECRETS[3]],
                    "env": {
                        "GITHUB_PERSONAL_ACCESS_TOKEN": CANARY_SECRETS[0],
                        "OPENAI_API_KEY": CANARY_SECRETS[1],
                    },
                },
                "remote": {
                    "url": f"https://svc:{CANARY_SECRETS[4]}@mcp.example.com/sse?token={CANARY_SECRETS[5]}",
                    "headers": {
                        "Authorization": f"Bearer {CANARY_SECRETS[2]}",
                    },
                },
            }
        }),
        encoding="utf-8",
    )

    (tmp_path / ".cursor").mkdir()
    (tmp_path / ".cursor" / "mcp.json").write_text(
        json.dumps({
            "mcpServers": {
                "github": {
                    "command": "npx",
                    "args": ["-y", "server-github"],
                    "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"},
                },
            }
        }),
        encoding="utf-8",
    )

    (tmp_path / ".codex").mkdir()
    (tmp_path / ".codex" / "config.toml").write_text(
        '[mcp_servers.remote]\n'
        'url = "https://mcp.example.com/sse"\n'
        f'http_headers = {{ Authorization = "Bearer {CANARY_SECRETS[6]}" }}\n',
        encoding="utf-8",
    )

    # Also include a malformed JSON file containing a canary secret
    malformed = tmp_path / "broken.json"
    malformed.write_text(
        f'{{"mcpServers": {{"x": {{"env": {{"K": "{CANARY_SECRETS[0]}"}}}}',
        encoding="utf-8",
    )

    exit_code = main([str(tmp_path), "--config", str(malformed), "--format", fmt, "--fail-on", "any"])
    captured = capsys.readouterr()
    combined = captured.out + "\n" + captured.err

    assert exit_code == 2  # broken.json produces MCP001
    for secret in CANARY_SECRETS:
        assert secret not in combined, f"Canary secret leaked in {fmt} output!"
