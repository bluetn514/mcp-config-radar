# Maintainer Profile

- **GitHub Handle**: `bluetn514`
- **Profile URL**: https://github.com/bluetn514
- **Repository**: https://github.com/bluetn514/mcp-config-radar
- **Role**: Creator and primary maintainer (write/admin access)

## Verifiable Contributions on `bluetn514/mcp-config-radar`

All remote commits at baseline were authored by `bluetn514`:
- `37fd1fe` (2026-09-25): `feat: initial MCP config parity CLI` — initial discovery, JSON/TOML loader, field-level drift comparison, and text/JSON/SARIF reporters.
- `c6720f5` (2026-09-25): `Rebrand as MCP Config Radar` — project naming, scope boundary, and CI SARIF example.
- `025fee1` (2026-09-25): `docs: add Simplified Chinese README` — bilingual English/Chinese documentation.

Local `0.2.0` engineering cycle (2026-12-15, prepared for review & push):
- Fixed PEP 639 `pyproject.toml` packaging error on `setuptools>=77`.
- Added Codex project config (`.codex/config.toml`), Antigravity (`.agents/mcp_config.json`, `~/.gemini/config/mcp_config.json`), VS Code user config, JSONC parsing, `MCP401`/`MCP402`/`MCP403` diagnostics, Markdown output, and cross-platform CI/test suite.

## Maintenance Philosophy

- Read-only by default; never silently rewrite user configs.
- Zero runtime dependencies to minimize supply-chain risk.
- Privacy-preserving defaults (`--user` is opt-in; reports never echo secret values).
- Evidence-based client adapters backed by official vendor documentation.
