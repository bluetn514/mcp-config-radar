# Ecosystem Channels & Submission Tracker

This document tracks candidate ecosystem directories, package registries, and developer communities for `mcp-config-radar`.

> **Policy:** External submissions are only executed after maintainer authorization and must strictly follow each target repository's contribution rules.

## 1. Package Registries & Releases

| Channel | Status | Live URL / Notes |
| --- | --- | --- |
| **PyPI (`mcp-config-radar`)** | **Live (`0.2.1`)** | https://pypi.org/project/mcp-config-radar/ (published via Trusted Publishing OIDC) |
| **GitHub Releases (`v0.2.0`, `v0.2.1`)** | **Live** | https://github.com/bluetn514/mcp-config-radar/releases/tag/v0.2.1 (wheel + sdist attached) |

## 2. GitHub Discoverability & Feedback

| Channel | Status | Details |
| --- | --- | --- |
| **GitHub Topics** | **Configured** | `ci-cd`, `cli`, `configuration`, `developer-tools`, `mcp`, `model-context-protocol`, `python`, `security`, `claude-code`, `codex`, `cursor`, `sarif`, `vscode` |
| **GitHub Discussions** | **Enabled** | https://github.com/bluetn514/mcp-config-radar/discussions |

## 3. Curated Lists & Ecosystem PRs

| Directory | Status | Notes / URL |
| --- | --- | --- |
| **`RoggeOhta/awesome-codex-cli`** | **PR Submitted (Open)** | https://github.com/RoggeOhta/awesome-codex-cli/pull/777 (added under `## Cross-Agent Tools`) |
| **`wong2/awesome-mcp-servers`** | **Blocked by Upstream Permissions** | Forked to `bluetn514/awesome-mcp-servers` (`add-mcp-config-radar` branch pushed), but upstream GraphQL `createPullRequest` returned permission error (`bluetn514 does not have the correct permissions to execute CreatePullRequest`). |
| **`hesreallyhim/awesome-claude-code`** | **Manual Web Form Only** | `CONTRIBUTING.md` explicitly prohibits `gh` CLI submissions and requires a human-submitted Web UI issue form (`recommend-resource.yml`) plus >=14 days active history or >=100 stars. |
| **`punkpeye/awesome-mcp-servers`** | **Not Applicable** | Scoped to runnable MCP servers and requires a Glama MCP server listing backlink; `mcp-config-radar` is a CLI governance tool. |

## 4. Developer Communities (Optional Launch Posts)

| Channel | Status | Purpose |
| --- | --- | --- |
| **r/mcp / r/codex / r/ClaudeAI** | Pending User Post | Share `uvx mcp-config-radar .` / `pip install mcp-config-radar` workflow to gather real user feedback |
| **Show HN / Dev.to** | Pending User Post | Technical write-up on value-free MCP config drift & SARIF scanning in CI |

## Ready-to-Use Submission Copy

### Short Description (English)
> **mcp-config-radar** — Read-only, zero-dependency CLI to detect MCP server configuration drift, missing clients, scope conflicts, and hardcoded secrets across Claude Code, Codex, Cursor, VS Code, Gemini CLI, Antigravity, Windsurf, and Claude Desktop, with secret-safe Text, JSON, Markdown, and SARIF reports.

### 简短介绍（中文）
> **mcp-config-radar** — 零运行时依赖的只读命令行工具，用于检测 Claude Code、Codex、Cursor、VS Code、Gemini CLI、Antigravity、Windsurf 和 Claude Desktop 之间的 MCP Server 配置漂移、预期客户端缺失、同客户端作用域冲突与明文凭证风险，支持 Text / JSON / Markdown / SARIF 脱敏报告。
