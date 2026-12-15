# Codex for Open Source — Application Form Draft

> **Submission URL:** https://openai.com/form/codex-for-oss/  
> **Status:** DRAFT — Do NOT submit until `0.2.0` is pushed, CI passes publicly, `v0.2.0` is released, and `[FILL IN]` fields are completed by `bluetn514`.

---

## Suggested Form Responses

### GitHub Username / Maintainer Handle
`bluetn514`

### Email / ChatGPT Account Email
`[FILL IN: your ChatGPT account email]`

### Primary Repository URL
`https://github.com/bluetn514/mcp-config-radar`

### Maintainer Role & Permissions
Creator and sole maintainer (repository owner with admin/write access).

### Project Description (Short)
`mcp-config-radar` is a zero-dependency, read-only Python CLI that detects MCP server configuration drift, missing client definitions, same-client scope conflicts, and potential hardcoded secrets across OpenAI Codex (`config.toml`), Claude Code, Cursor, VS Code (JSONC), Gemini CLI, Antigravity, Windsurf, and Claude Desktop—producing secret-safe Text, JSON, Markdown, and SARIF 2.1.0 reports for local workflows and CI.

### Why This Project Matters to the Open Source / Codex Ecosystem (Honest & Specific)
Teams adopting multiple AI coding tools—especially alongside OpenAI Codex's TOML `[mcp_servers]` format and JSON/JSONC-based editors like Cursor, Claude Code, and VS Code—frequently hit subtle configuration drift where an MCP server works in one tool and fails in another. Existing sync utilities modify local files, while runtime scanners execute server commands. `mcp-config-radar` fills the read-only CI governance gap: it never executes servers, makes zero network calls, requires zero runtime dependencies, and guarantees that command arguments, environment variable values, URL credentials, and HTTP header values never appear in reports or SARIF logs.

**Current Stage Note (Transparent):** `mcp-config-radar` is an early-stage project (currently `[UPDATE WITH LIVE STAR/RELEASE COUNT AT SUBMISSION TIME]`). While community adoption is still growing, cross-client MCP config parity—particularly bridging Codex TOML and JSON/JSONC editors—is an active friction point for multi-tool developers.

### How Codex / ChatGPT Pro Will Be Used Over the Next 6 Months
1. **Cross-Client Adapter Maintenance:** Rapidly track MCP config format changes across Codex CLI, Claude Code, Cursor, VS Code, Gemini CLI, and Antigravity with sanitized test fixtures.
2. **Security & Secret-Safety Auditing:** Expand canary secret-leakage tests and hygiene diagnostics (`MCP401`/`MCP402`/`MCP403`) while preserving strict value-free reporting.
3. **Cross-Platform Quality & Issue Triage:** Maintain 85%+ test coverage across Windows, macOS, and Linux, triage early user bug reports, and support PyPI/GitHub release automation.
4. **Safe Remediation Preview:** Design an opt-in, preview-first `--diff` helper that helps developers translate MCP server definitions cleanly into Codex TOML without silently overwriting configs.
