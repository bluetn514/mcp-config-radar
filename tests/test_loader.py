"""Tests for JSON, JSONC, TOML loading and error handling."""

from __future__ import annotations

from pathlib import Path

from mcp_config_radar.loader import _strip_jsonc, load_sources
from mcp_config_radar.models import ConfigSource


def test_strip_jsonc_preserves_strings_and_removes_comments_and_trailing_commas() -> None:
    raw = """{
  // line comment with https://example.com
  "servers": {
    "docs": {
      "url": "https://docs.example.com/mcp", /* inline comment */
      "args": [
        "--flag", // trailing comma next
      ],
    },
  },
}
"""
    stripped = _strip_jsonc(raw)
    assert '"https://docs.example.com/mcp"' in stripped
    assert "line comment" not in stripped
    assert "inline comment" not in stripped
    assert stripped.count("\n") == raw.count("\n")


def test_load_jsonc_and_toml_and_bom(tmp_path: Path) -> None:
    vscode_file = tmp_path / ".vscode" / "mcp.json"
    vscode_file.parent.mkdir()
    vscode_file.write_bytes(
        b"\xef\xbb\xbf"
        + b'{\n'
        + b'  // VS Code comment\n'
        + b'  "servers": {\n'
        + b'    "github": { "command": "npx", "args": ["-y", "pkg",], },\n'
        + b'  },\n'
        + b'}\n'
    )

    codex_file = tmp_path / ".codex" / "config.toml"
    codex_file.parent.mkdir()
    codex_file.write_text(
        '[mcp_servers.github]\ncommand = "npx"\nargs = ["-y", "pkg"]\n',
        encoding="utf-8",
    )

    sources = [
        ConfigSource(client="vscode", path=vscode_file, root=tmp_path, scope="project"),
        ConfigSource(client="codex", path=codex_file, root=tmp_path, scope="project"),
    ]
    result = load_sources(sources, tmp_path)
    assert result.errors == []
    assert len(result.documents) == 2
    assert "github" in result.documents[0].servers
    assert "github" in result.documents[1].servers


def test_shared_settings_without_mcp_section_do_not_error(tmp_path: Path) -> None:
    gemini = tmp_path / ".gemini" / "settings.json"
    gemini.parent.mkdir()
    gemini.write_text('{"theme": "dark"}', encoding="utf-8")

    codex = tmp_path / ".codex" / "config.toml"
    codex.parent.mkdir()
    codex.write_text('model = "gpt-5"\n', encoding="utf-8")

    sources = [
        ConfigSource(client="gemini", path=gemini, root=tmp_path, scope="project"),
        ConfigSource(client="codex", path=codex, root=tmp_path, scope="user"),
    ]
    result = load_sources(sources, tmp_path)
    assert result.errors == []
    assert [len(doc.servers) for doc in result.documents] == [0, 0]


def test_explicit_file_without_server_map_still_errors(tmp_path: Path) -> None:
    cfg = tmp_path / "settings.json"
    cfg.write_text('{"theme": "dark"}', encoding="utf-8")
    result = load_sources(
        [ConfigSource(client="custom", path=cfg, root=tmp_path, scope="explicit")],
        tmp_path,
    )
    assert len(result.errors) == 1
    assert result.errors[0].code == "MCP001"


def test_malformed_and_duplicate_keys_produce_mcp001(tmp_path: Path) -> None:
    dup = tmp_path / "dup.json"
    dup.write_text('{"mcpServers": {"a": {}, "a": {}}}', encoding="utf-8")

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not valid json", encoding="utf-8")

    bad_toml = tmp_path / "bad.toml"
    bad_toml.write_text("[mcp_servers.a\ncommand = 123\n", encoding="utf-8")

    bad_root = tmp_path / "list.json"
    bad_root.write_text("[]", encoding="utf-8")

    bad_srv = tmp_path / "bad_srv.json"
    bad_srv.write_text('{"mcpServers": {"ok": "not-an-object"}}', encoding="utf-8")

    empty_name = tmp_path / "empty_name.json"
    empty_name.write_text('{"mcpServers": {"  ": {"command": "node"}}}', encoding="utf-8")

    missing = tmp_path / "missing.json"

    sources = [
        ConfigSource("custom", p, tmp_path, "explicit")
        for p in (dup, bad_json, bad_toml, bad_root, bad_srv, empty_name, missing)
    ]
    result = load_sources(sources, tmp_path)
    assert len(result.errors) == 7
    assert all(err.code == "MCP001" for err in result.errors)
