"""Tests for project and user-level MCP configuration discovery."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from mcp_config_radar.discovery import discover_sources, infer_client


def test_discover_project_configs_and_prunes_ignored_dirs(tmp_path: Path) -> None:
    (tmp_path / ".mcp.json").write_text("{}", encoding="utf-8")
    (tmp_path / ".cursor").mkdir()
    (tmp_path / ".cursor" / "mcp.json").write_text("{}", encoding="utf-8")
    (tmp_path / ".vscode").mkdir()
    (tmp_path / ".vscode" / "mcp.json").write_text("{}", encoding="utf-8")
    (tmp_path / ".gemini").mkdir()
    (tmp_path / ".gemini" / "settings.json").write_text("{}", encoding="utf-8")
    (tmp_path / ".codex").mkdir()
    (tmp_path / ".codex" / "config.toml").write_text("", encoding="utf-8")
    (tmp_path / ".agents").mkdir()
    (tmp_path / ".agents" / "mcp_config.json").write_text("{}", encoding="utf-8")

    # Pruned directories must not be traversed
    for ignored in (".git", "node_modules", ".venv", "dist"):
        ignored_dir = tmp_path / ignored
        ignored_dir.mkdir()
        (ignored_dir / ".mcp.json").write_text("{}", encoding="utf-8")

    sources = discover_sources(tmp_path)
    clients = {s.client: s for s in sources}

    assert set(clients) == {
        "antigravity",
        "claude-code",
        "codex",
        "cursor",
        "gemini",
        "vscode",
    }
    assert all(s.scope == "project" for s in sources)
    assert clients["antigravity"].display_path == ".agents/mcp_config.json"
    assert clients["codex"].display_path == ".codex/config.toml"


def test_discover_user_sources_cross_platform(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    project = tmp_path / "proj"
    project.mkdir()
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    fake_appdata = tmp_path / "appdata"
    fake_appdata.mkdir()
    fake_codex = tmp_path / "custom_codex"
    fake_codex.mkdir()

    # Populate simulated user-level files across Windows/macOS/Linux conventions
    (fake_codex / "config.toml").write_text("", encoding="utf-8")
    (fake_home / ".claude.json").write_text("{}", encoding="utf-8")
    (fake_home / ".cursor").mkdir()
    (fake_home / ".cursor" / "mcp.json").write_text("{}", encoding="utf-8")
    (fake_home / ".gemini" / "config").mkdir(parents=True)
    (fake_home / ".gemini" / "settings.json").write_text("{}", encoding="utf-8")
    (fake_home / ".gemini" / "config" / "mcp_config.json").write_text("{}", encoding="utf-8")
    (fake_home / ".codeium" / "windsurf").mkdir(parents=True)
    (fake_home / ".codeium" / "windsurf" / "mcp_config.json").write_text("{}", encoding="utf-8")
    (fake_appdata / "Code" / "User").mkdir(parents=True)
    (fake_appdata / "Code" / "User" / "mcp.json").write_text("{}", encoding="utf-8")
    (fake_appdata / "Claude").mkdir(parents=True)
    (fake_appdata / "Claude" / "claude_desktop_config.json").write_text("{}", encoding="utf-8")

    monkeypatch.setattr(Path, "home", staticmethod(lambda: fake_home))
    monkeypatch.setenv("CODEX_HOME", str(fake_codex))
    monkeypatch.setenv("APPDATA", str(fake_appdata))

    sources = discover_sources(project, include_user=True)
    clients = {s.client for s in sources}
    assert clients == {
        "antigravity",
        "claude-code-user",
        "claude-desktop",
        "codex",
        "cursor",
        "gemini",
        "vscode-user",
        "windsurf",
    }
    assert all(s.scope == "user" for s in sources)


def test_discover_explicit_paths(tmp_path: Path) -> None:
    custom = tmp_path / "team" / "custom-mcp.json"
    custom.parent.mkdir()
    custom.write_text("{}", encoding="utf-8")

    sources = discover_sources(tmp_path, explicit=[Path("team/custom-mcp.json")])
    assert len(sources) == 1
    assert sources[0].client == "custom"
    assert sources[0].scope == "explicit"
    assert sources[0].display_path == "team/custom-mcp.json"


def test_discover_skips_symlinks(tmp_path: Path) -> None:
    target = tmp_path / "real.json"
    target.write_text('{"mcpServers": {}}', encoding="utf-8")
    link = tmp_path / ".mcp.json"
    try:
        os.symlink(target, link)
    except OSError:
        pytest.skip("Symlink creation requires elevated privileges on this Windows host")

    sources = discover_sources(tmp_path)
    assert sources == []


@pytest.mark.parametrize(
    ("path_str", "expected"),
    [
        ("/repo/.codex/config.toml", "codex"),
        ("/repo/.agents/mcp_config.json", "antigravity"),
        ("/home/alice/.gemini/config/mcp_config.json", "antigravity"),
        ("/home/alice/.gemini/settings.json", "gemini"),
        ("/home/alice/.codeium/windsurf/mcp_config.json", "windsurf"),
        ("/repo/.cursor/mcp.json", "cursor"),
        ("/repo/.vscode/mcp.json", "vscode"),
        ("/home/alice/.config/Code/User/mcp.json", "vscode"),
        ("/home/claude/.claude.json", "claude-code"),
        ("/repo/.mcp.json", "claude-code"),
        ("/home/alice/Library/Application Support/Claude/claude_desktop_config.json", "claude-desktop"),
        ("/repo/mcp.json", "mcp"),
        ("/repo/other.json", "custom"),
    ],
)
def test_infer_client(path_str: str, expected: str) -> None:
    assert infer_client(Path(path_str)) == expected
