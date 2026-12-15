# Ecosystem Channels & Pending Submissions

This document tracks candidate ecosystem directories, registries, and developer communities for `mcp-config-radar`.

> **Policy:** No external PR, package upload, or community post is submitted without explicit maintainer approval. Items below are prepared and verified for accuracy, awaiting review.

## 1. Package Registries

| Channel | Status | Eligibility / Requirements | Notes |
| --- | --- | --- | --- |
| **PyPI (`mcp-config-radar`)** | Pending Approval | Valid `pyproject.toml`, `build` + `twine check`, README, LICENSE | Enables `pip install mcp-config-radar` and `uvx mcp-config-radar` without cloning |
| **GitHub Releases (`v0.2.0`)** | Pending Approval | Git tag `v0.2.0`, passing CI, release notes | `.github/workflows/release.yml` builds sdist/wheel automatically on `v*` tag push |

## 2. Official & Community MCP Lists

| Directory | Status | Submission Method | Fit & Differentiation |
| --- | --- | --- | --- |
| **Official MCP Servers / Ecosystem Docs** | Pending Approval | PR / community listing (verify current contribution rules) | Developer tooling / configuration governance category |
| **punkpeye/awesome-mcp-servers** (or equivalent MCP tools lists) | Pending Approval | PR adding 1-line description under Utilities / DevTools | Read-only, secret-safe multi-client drift & CI SARIF checker |
| **Awesome Codex / Awesome Claude Code / Awesome Cursor lists** | Pending Approval | PR to relevant client-specific awesome lists | Solves multi-tool config drift between Codex TOML and JSON/JSONC clients |

## 3. GitHub Discoverability

- **Current Topics**: `ci-cd`, `cli`, `configuration`, `developer-tools`, `mcp`, `model-context-protocol`, `python`, `security`
- **Recommended Additional Topics** (Pending Approval in repo settings): `codex`, `claude-code`, `cursor`, `vscode`, `sarif`

## 4. Developer Communities (Launch / Feedback Channels)

| Channel | Status | Purpose |
| --- | --- | --- |
| **GitHub Discussions (repo)** | Pending Approval | Q&A, client adapter requests, real user feedback |
| **r/mcp / r/ClaudeAI / r/codex** | Pending Approval | Gather real multi-client workflow pain points after `v0.2.0` + PyPI release |
| **Show HN / Lobsters / Dev.to** | Pending Approval | Share concise technical post once PyPI install (`pip install mcp-config-radar`) is live |

## Ready-to-Use Submission Copy

### Short Description (English)
> **mcp-config-radar** — Read-only, zero-dependency CLI to detect MCP server configuration drift, missing clients, scope conflicts, and hardcoded secrets across Claude Code, Codex, Cursor, VS Code, Gemini CLI, Antigravity, Windsurf, and Claude Desktop, with secret-safe Text, JSON, Markdown, and SARIF reports.

### 简短介绍（中文）
> **mcp-config-radar** — 零运行时依赖的只读命令行工具，用于检测 Claude Code、Codex、Cursor、VS Code、Gemini CLI、Antigravity、Windsurf 和 Claude Desktop 之间的 MCP Server 配置漂移、预期客户端缺失、同客户端作用域冲突与明文凭证风险，支持 Text / JSON / Markdown / SARIF 脱敏报告。
