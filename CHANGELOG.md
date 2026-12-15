# Changelog

## 0.2.1 — 2026-12-15

### Changed
- Configured PyPI Trusted Publishing (OIDC) in `.github/workflows/release.yml` for automated wheel/sdist releases to PyPI.

## 0.2.0 — 2026-12-15

### Added
- Project-level discovery for OpenAI Codex (`.codex/config.toml`) and Google Antigravity (`.agents/mcp_config.json`).
- User-level (`--user`) discovery for Antigravity (`~/.gemini/config/mcp_config.json`) and VS Code user `mcp.json` across Linux, macOS, and Windows.
- JSONC support (`//` line comments, `/* */` block comments, trailing commas) while preserving string literals and line numbers.
- Graceful handling of shared client settings files (`settings.json`, `.claude.json`, `config.toml`) that do not yet define an MCP server table.
- Schema normalization for `serverUrl`/`httpUrl` and Codex `http_headers`/`env_http_headers`.
- Secret-safe diagnostics: `MCP401` (potential hardcoded secret location), `MCP402` (incomplete/ambiguous server config), and `MCP403` (same-client scope conflict).
- `--format markdown` output for GitHub step summaries and PR reviews.
- Filtering and CI options: `--ignore-server`, `--ignore-field`, `--no-secret-check`, and `--fail-on any`.
- Automated test suite (`tests/`), cross-OS GitHub Actions CI, release workflow, issue/PR templates, `CODE_OF_CONDUCT.md`, `ROADMAP.md`, and `docs/TROUBLESHOOTING.md`.

### Fixed
- Removed deprecated PEP 639 license classifier from `pyproject.toml` so `pip install .` succeeds on `setuptools>=77`.
- Fixed `infer_client` precedence so Antigravity `mcp_config.json` and `.claude.json` inside paths containing `claude` are classified accurately.

## 0.1.0 — 2026-09-25

- Discover MCP configuration used by Claude Code, Cursor, VS Code, and Gemini CLI in a project.
- Optionally inspect common user-level config locations for Codex, Claude Desktop, Claude Code, Cursor, Windsurf, and Gemini CLI.
- Compare same-named server entries without printing configuration values.
- Report missing server definitions for explicitly expected clients.
- Emit text, JSON, or SARIF and return CI-friendly exit codes.
