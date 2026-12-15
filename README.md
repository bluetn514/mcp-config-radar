# MCP Config Radar

[English](README.md) · [简体中文](README.zh-CN.md)

**Detect MCP server configuration drift, scope conflicts, and hardcoded secrets across AI coding tools with secret-safe, CI-friendly reports.**

[![CI](https://github.com/bluetn514/mcp-config-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/bluetn514/mcp-config-radar/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/mcp-config-radar)](https://pypi.org/project/mcp-config-radar/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/runtime-zero%20dependencies-2E8B57)](#installation)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

When the same MCP server is configured across **Claude Code**, **OpenAI Codex**, **Cursor**, **VS Code**, **Gemini CLI**, and **Antigravity**, small differences in command arguments, environment variable names, or HTTP headers can make a server work in one editor and silently fail in another. `mcp-config-radar` scans those configs locally—read-only and without runtime dependencies—and emits CI-friendly reports without printing sensitive values.

![MCP Config Radar compares client config files and reports field names without exposing values](docs/overview.svg)

## Why MCP Config Radar?

- **Read-only by design**: Unlike sync/transpiler tools that overwrite client configs or runtime tools that execute servers, `mcp-config-radar` never modifies files, spawns processes, or makes network requests.
- **Cross-format parity**: Normalizes JSON, JSONC (`//` comments, `/* */` blocks, trailing commas), and Codex TOML (`[mcp_servers]`, `http_headers`) alongside field aliases such as `url` / `serverUrl` / `httpUrl`.
- **Value-free reports**: Command args, environment variable values, URL credentials, and HTTP header values are compared in memory and **never** written to `text`, `json`, `markdown`, or `sarif` output.
- **Zero runtime dependencies**: Built exclusively on the Python 3.11+ standard library.

## Installation

Requires Python 3.11 or newer.

Install from PyPI:

```bash
python -m pip install mcp-config-radar
mcp-config-radar .
```

Or run directly without a permanent install using `uvx`:

```bash
uvx mcp-config-radar .
```

Or install from a local clone:

```bash
git clone https://github.com/bluetn514/mcp-config-radar.git
cd mcp-config-radar
python -m pip install .
```

You can also run without installing console scripts:

```bash
python -m mcp_config_radar .
```

## Quick start

Try the bundled example:

```bash
mcp-config-radar examples/project
```

Actual output:

```text
mcp-config-radar 0.2.0

Scanned 3 config(s) and 3 server definition(s).
  claude-code      .mcp.json (1 server(s))
  cursor           .cursor/mcp.json (1 server(s))
  vscode           .vscode/mcp.json (1 server(s))

CONFIGURATION DRIFT
  DRIFT     server 'github' differs between .mcp.json and .cursor/mcp.json; fields: env
  DRIFT     server 'github' differs between .cursor/mcp.json and .vscode/mcp.json; fields: env
  Values for command args, environment variables, and HTTP headers are never printed.

Summary: 2 drift, 0 missing expected server(s), 0 conflict(s), 0 hygiene warning(s), 0 config error(s).
```

Or try the multi-client example covering **Antigravity**, **Codex** (TOML), **Cursor**, and **VS Code** (JSONC):

```bash
mcp-config-radar examples/multi-client
```

Actual output:

```text
mcp-config-radar 0.2.0

Scanned 4 config(s) and 6 server definition(s).
  antigravity      .agents/mcp_config.json (2 server(s))
  codex            .codex/config.toml (2 server(s))
  cursor           .cursor/mcp.json (1 server(s))
  vscode           .vscode/mcp.json (1 server(s))

CONFIGURATION DRIFT
  DRIFT     server 'github' differs between .agents/mcp_config.json and .cursor/mcp.json; fields: env
  DRIFT     server 'github' differs between .codex/config.toml and .cursor/mcp.json; fields: env
  DRIFT     server 'github' differs between .cursor/mcp.json and .vscode/mcp.json; fields: env
  Values for command args, environment variables, and HTTP headers are never printed.

Summary: 3 drift, 0 missing expected server(s), 0 conflict(s), 0 hygiene warning(s), 0 config error(s).
```

## Diagnostic & finding codes

| Code | Severity | Meaning |
| --- | --- | --- |
| `MCP001` | `error` | Unreadable file, duplicate JSON key, invalid JSON/JSONC/TOML, or invalid server map |
| `MCP201` | `warning` | Same-named server differs across two different client families (reports differing field names only) |
| `MCP301` | `warning` | Server is missing from a client named via `--expect` |
| `MCP401` | `warning` | Potential hardcoded secret literal in `env`, `headers`, `url`, or `args` (reports field path only) |
| `MCP402` | `warning` | Incomplete or ambiguous server definition (e.g., missing `command`/`url`, both set, or malformed `args`) |
| `MCP403` | `warning` | Same-client scope conflict (e.g., project vs `--user` config for the same client disagree) |

## Supported config locations

Project discovery searches the project tree and skips dependency/build folders such as `.git`, `node_modules`, `.venv`, `vendor`, and `dist`.

| Client | Project config | `--user` config |
| --- | --- | --- |
| Claude Code | `.mcp.json` | `~/.claude.json` |
| Codex | `.codex/config.toml` | `$CODEX_HOME/config.toml` / `~/.codex/config.toml` |
| Antigravity | `.agents/mcp_config.json` | `~/.gemini/config/mcp_config.json` |
| Cursor | `.cursor/mcp.json` | `~/.cursor/mcp.json` |
| VS Code | `.vscode/mcp.json` (JSON & JSONC) | OS-specific `Code/User/mcp.json` |
| Gemini CLI | `.gemini/settings.json` | `~/.gemini/settings.json` |
| Claude Desktop | — | OS-specific `claude_desktop_config.json` |
| Windsurf | — | `~/.codeium/windsurf/mcp_config.json` |

User-level files are only inspected when you pass `--user`. Pass any other file explicitly with `--config PATH`.

## CLI examples

### Include user-level config

```bash
mcp-config-radar . --user
```

### Require the same servers in selected clients

```bash
mcp-config-radar . --expect cursor,vscode,codex
```

### Suppress expected differences

```bash
mcp-config-radar . --ignore-server local-dev --ignore-field env
```

### Machine-readable, Markdown, and SARIF reports

```bash
mcp-config-radar . --format json > mcp-config-radar.json
mcp-config-radar . --format markdown >> "$GITHUB_STEP_SUMMARY"
mcp-config-radar . --format sarif > mcp-config-radar.sarif
```

See [examples/ci/mcp-config-radar.yml](examples/ci/mcp-config-radar.yml) for uploading SARIF in GitHub Actions.

### Control CI failure behavior

- `--fail-on drift` (default): exit `1` on `MCP201`, `MCP301`, or `MCP403`.
- `--fail-on any`: also exit `1` on `MCP401` and `MCP402` hygiene warnings.
- `--fail-on never`: exit `0` unless `MCP001` parse/load errors occur (which always exit `2`).

## Privacy and safety

- Read-only: never rewrites config files, executes server commands, or contacts remote MCP endpoints.
- Values stay in memory during comparison and are excluded from all report formats.
- `--user` is opt-in so personal configurations are never scanned unexpectedly.
- See [SECURITY.md](SECURITY.md) for private vulnerability reporting.

## Related projects

- [`mcp-sync`](https://github.com/zweiklang/mcp-sync) — synchronizes MCP server configurations across clients (write/sync workflow).
- [`mcp-doctor`](https://github.com/realwigu/mcp-doctor) — server health diagnosis, runtime checks, and benchmarks.
- [`mcp-config-doctor`](https://github.com/aolingge/mcp-config-doctor) — single-config validation and setup diagnostics.
- [`egao1980/mcp-parity`](https://github.com/egao1980/mcp-parity) — MCP protocol interoperability testing across SDKs.

## Documentation & governance

- [Troubleshooting & FAQ](docs/TROUBLESHOOTING.md)
- [Roadmap](ROADMAP.md)
- [Changelog](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)

## License

MIT. See [LICENSE](LICENSE).
