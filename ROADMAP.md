# Roadmap

MCP Config Radar aims to remain a focused, zero-dependency, read-only, secret-safe CLI for multi-client MCP configuration parity and CI governance.

## Completed (0.1.0 – 0.2.0)

- Cross-client discovery for Claude Code, Cursor, VS Code, Gemini CLI, Codex, Antigravity, Claude Desktop, and Windsurf (project and `--user` scopes).
- JSON, JSONC (comments and trailing commas), and Codex TOML parsing with duplicate JSON key detection (`MCP001`).
- Secret-safe field-level drift comparison (`MCP201`), expected-client enforcement (`MCP301`), and same-client scope conflict detection (`MCP403`).
- Hygiene diagnostics for potential hardcoded secrets (`MCP401`) and incomplete/ambiguous server definitions (`MCP402`).
- Text, JSON, SARIF 2.1.0, and GitHub-Flavored Markdown reporting (`--format markdown`).
- Cross-OS test suite (`ubuntu-latest`, `windows-latest`, `macos-latest`) and reproducible build/release workflows.

## Near-Term (0.3.x)

- **PyPI Publication**: Publish signed/trusted releases to PyPI for one-line `pip install mcp-config-radar` and `uvx mcp-config-radar`.
- **Additional Client Adapters**: Evaluate community-requested adapters (e.g., Cline, Roo Code, Zed, JetBrains IDEs) backed by official documentation.
- **YAML Config Support**: Evaluate opt-in or lightweight YAML parsing if major MCP clients standardize on YAML, while preserving zero mandatory runtime dependencies if possible.
- **Config Baseline / Suppression File**: Support a repo-local `.mcp-radar.toml` or `.mcp-radar.json` for persistent `--expect`, `--ignore-server`, and `--ignore-field` rules in CI.

## Medium-Term (0.4.x+)

- **Opt-In Safe Remediation Preview**: Read-only `--diff` / plan output showing how a canonical server entry maps to target client formats, with explicit user confirmation and automatic timestamped backups before any future `--apply` mode.
- **GitHub Action Wrapper**: Provide a composite GitHub Action for zero-boilerplate PR drift summaries and SARIF upload.

## Non-Goals

- Acting as a runtime MCP proxy or launching untrusted local server binaries.
- Making live network requests to remote MCP endpoints during static configuration scans.
- Printing raw secret values, tokens, headers, or command arguments in any report format.
