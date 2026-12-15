# Project Impact — Why MCP Config Radar Matters

## The Ecosystem Problem

Developers increasingly run multiple AI coding clients side by side in the same repository—such as **OpenAI Codex** (`.codex/config.toml` / `~/.codex/config.toml`), **Claude Code** (`.mcp.json`), **Cursor** (`.cursor/mcp.json`), **VS Code** (`.vscode/mcp.json`), **Gemini CLI** (`.gemini/settings.json`), and **Antigravity** (`.agents/mcp_config.json`).

Each client uses different file locations, root keys (`mcpServers`, `servers`, `[mcp_servers]`), formats (JSON, JSONC, TOML), and transport field aliases (`url` vs `serverUrl`, `headers` vs `http_headers`). As a result:
- Teams silently accumulate **configuration drift** across editors, causing an MCP server to work in one client and fail in another.
- CI pipelines lack a **secret-safe** check because printing raw config diffs risks exposing API keys, bearer tokens, or internal URLs in CI logs.
- Hardcoded credentials or malformed JSON/TOML entries often go unnoticed until runtime.

## Differentiation from Existing Tools

| Tool Category | Typical Behavior | MCP Config Radar |
| --- | --- | --- |
| **Sync / Transpiler CLIs** (`mcp-sync`, etc.) | Write or overwrite client configs | **Read-only** verification; safe to run in CI on untrusted PRs |
| **Runtime Health / Security Scanners** (`mcp-doctor`, `mcp-audit`) | Launch server processes or audit single-client tool poisoning | **Zero execution, zero network**; focuses on cross-client parity, schema drift, scope conflicts, and value-free CI/SARIF reporting |

## Verifiable Technical Value

- **Zero runtime dependencies** (Python >= 3.11 stdlib only: `tomllib`, `json`, `urllib.parse`, `argparse`), keeping supply-chain attack surface minimal.
- **Value-free reporting guarantee**: command args, environment variable values, URL credentials, and HTTP header values are never emitted in `text`, `json`, `markdown`, or `sarif` outputs (verified by automated canary secret tests).
- **Direct Codex ecosystem support**: supports both project `.codex/config.toml` and `$CODEX_HOME/config.toml` (`[mcp_servers]`, `http_headers`, `env_http_headers`) alongside JSON/JSONC editors.
