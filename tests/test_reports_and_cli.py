"""Integration tests for text, JSON, Markdown, SARIF reports and CLI flags."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from mcp_config_radar import __version__
from mcp_config_radar.cli import main

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_examples_project_all_formats(capsys: pytest.CaptureFixture[str]) -> None:
    example = REPO_ROOT / "examples" / "project"
    code = main([str(example)])
    out = capsys.readouterr().out
    assert code == 1
    assert f"mcp-config-radar {__version__}" in out
    assert "CONFIGURATION DRIFT" in out
    assert "DRIFT" in out

    code = main([str(example), "--format", "json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 1
    assert payload["schemaVersion"] == 1
    assert payload["summary"]["configs"] == 3
    assert payload["summary"]["byCode"]["MCP201"] == 2

    code = main([str(example), "--format", "sarif"])
    sarif = json.loads(capsys.readouterr().out)
    assert code == 1
    assert sarif["version"] == "2.1.0"
    assert len(sarif["runs"][0]["results"]) == 2

    code = main([str(example), "--format", "markdown"])
    md = capsys.readouterr().out
    assert code == 1
    assert f"## MCP Config Radar `{__version__}`" in md
    assert "| `MCP201` |" in md


def test_examples_multi_client_with_codex_and_antigravity(
    capsys: pytest.CaptureFixture[str],
) -> None:
    example = REPO_ROOT / "examples" / "multi-client"
    code = main([str(example), "--format", "json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 1
    assert payload["summary"]["configs"] == 4
    assert payload["summary"]["byCode"]["MCP201"] == 3
    assert payload["summary"]["byCode"]["MCP401"] == 0


def test_fail_on_modes_and_no_secret_check(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / ".mcp.json").write_text(
        json.dumps({
            "mcpServers": {
                "github": {
                    "command": "npx",
                    "env": {"GITHUB_TOKEN": "ghp_1234567890abcdef1234567890abcdef"},
                }
            }
        }),
        encoding="utf-8",
    )

    # Default --fail-on drift ignores MCP401-only exit code
    assert main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "CONFIG HYGIENE" in out

    # --fail-on any fails on MCP401
    assert main([str(tmp_path), "--fail-on", "any"]) == 1
    capsys.readouterr()

    # --no-secret-check suppresses MCP401
    assert main([str(tmp_path), "--fail-on", "any", "--no-secret-check"]) == 0
    capsys.readouterr()

    # --fail-on never returns 0 even when drift exists
    (tmp_path / ".cursor").mkdir()
    (tmp_path / ".cursor" / "mcp.json").write_text(
        '{"mcpServers": {"github": {"command": "uvx"}}}',
        encoding="utf-8",
    )
    assert main([str(tmp_path), "--fail-on", "never"]) == 0
    capsys.readouterr()


def test_empty_directory_and_cli_error_cases(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "No supported MCP config files found." in out

    with pytest.raises(SystemExit) as exc:
        main([str(tmp_path / "nonexistent")])
    assert exc.value.code == 2

    with pytest.raises(SystemExit) as exc2:
        main([str(tmp_path), "--expect", "unknown-client"])
    assert exc2.value.code == 2
