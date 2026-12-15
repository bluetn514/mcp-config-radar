# Troubleshooting & FAQ

## Installation Issues

### `pip install .` fails with `License classifiers have been superseded by license expressions`
Older versions (`0.1.0`) included both PEP 639 `license = "MIT"` and the legacy classifier `License :: OSI Approved :: MIT License`, which `setuptools>=77` rejects. Upgrade to `0.2.0` or newer.

### `mcp-config-radar` command is not found after installing
Ensure your Python Scripts/bin directory is on `PATH`, or invoke the module directly:

```bash
python -m mcp_config_radar .
```

Or run inside a virtual environment without global PATH changes using `uv`:

```bash
uv run --with . mcp-config-radar .
```

## Discovery & Client Detection

### Why wasn't my user-level `~/.codex/config.toml` or `~/.cursor/mcp.json` scanned?
By default, `mcp-config-radar` scans only the target project directory so personal credentials and unrelated user setups are not included unexpectedly. Pass `--user` to include user-level config paths, or `--config PATH` to include a specific file.

### Does `mcp-config-radar` support VS Code JSONC (`//` comments and trailing commas)?
Yes, starting in `0.2.0`. Comments and trailing commas in `.vscode/mcp.json` (and other JSON configs) are stripped safely without modifying URLs inside strings.

### Why didn't an empty `.gemini/settings.json` or `.codex/config.toml` trigger `MCP001`?
Files such as `settings.json`, `.claude.json`, and `config.toml` store general client preferences in addition to MCP servers. When discovered automatically without an MCP section, they are treated as having `0` servers rather than a syntax error. Dedicated MCP files (`.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`, `.agents/mcp_config.json`) or files explicitly passed via `--config` still report `MCP001` if no server map is found.

## Diagnostics & Exit Codes

### What do the exit codes mean in CI?
- `0`: No config errors (`MCP001`) and no failure condition triggered for the chosen `--fail-on` mode.
- `1`: Findings matched `--fail-on`:
  - `--fail-on drift` (default): fails on `MCP201` (cross-client drift), `MCP301` (missing expected client), or `MCP403` (same-client scope conflict).
  - `--fail-on any`: also fails on `MCP401` (potential hardcoded secret) and `MCP402` (incomplete server config).
  - `--fail-on never`: never exits `1` on findings (still exits `2` on `MCP001` parse/load errors).
- `2`: Invalid CLI usage or unreadable/malformed configuration (`MCP001`).

### `MCP401` flagged a non-secret string or intentional difference
- Use environment variable references such as `${GITHUB_TOKEN}`, `${env:GITHUB_TOKEN}`, or `$API_KEY` instead of literal values.
- If a check is intentional (e.g., an internal test fixture), pass `--no-secret-check`, `--ignore-server NAME`, or `--ignore-field FIELD`.

## Reporting a Bug

Please open an issue using the Bug Report template and **never paste real tokens, API keys, or unredacted config files**.
