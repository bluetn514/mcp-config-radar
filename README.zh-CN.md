# MCP Config Radar

[English](README.md) · [简体中文](README.zh-CN.md)

**在不同 AI 编程工具之间检测 MCP 服务器配置漂移、作用域冲突与明文凭证风险，生成不泄露敏感值的 CI 报告。**

[![CI](https://github.com/bluetn514/mcp-config-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/bluetn514/mcp-config-radar/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/mcp-config-radar)](https://pypi.org/project/mcp-config-radar/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![零运行时依赖](https://img.shields.io/badge/runtime-zero%20dependencies-2E8B57)](#安装)
[![许可证：MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

当同一个 MCP 服务器同时配置在 **Claude Code**、**OpenAI Codex**、**Cursor**、**VS Code**、**Gemini CLI** 和 **Antigravity** 中时，参数、环境变量名或 HTTP 请求头的微小差异就可能导致它在一个客户端正常、在另一个客户端静默失败。`mcp-config-radar` 采用只读方式、零运行时依赖地在本地比对配置，并输出不暴露任何敏感值的报告。

![MCP Config Radar 比较不同客户端的配置文件，并只报告发生差异的字段](docs/overview.svg)

## 为什么选择 MCP Config Radar？

- **只读与零执行**：不同于会改写配置的同步工具或会启动服务的运行时检测工具，本工具不会修改文件、不会拉起本地进程、也不会发起网络请求。
- **跨格式兼容**：原生解析 JSON、JSONC（`//` 注释、`/* */` 块注释、尾随逗号）以及 Codex TOML（`[mcp_servers]`、`http_headers`），并统一 `url` / `serverUrl` / `httpUrl` 等字段别名。
- **报告脱敏保证**：命令参数、环境变量值、URL 凭证和 HTTP 请求头值仅在内存中比对，**绝不**输出到 `text`、`json`、`markdown` 或 `sarif` 报告中。
- **零运行时依赖**：仅使用 Python 3.11+ 标准库，供应链风险极低。

## 安装

需要 Python 3.11 或更高版本。

从 PyPI 安装：

```bash
python -m pip install mcp-config-radar
mcp-config-radar .
```

也可以用 `uvx` 直接运行而无需全局安装：

```bash
uvx mcp-config-radar .
```

或从本地克隆安装：

```bash
git clone https://github.com/bluetn514/mcp-config-radar.git
cd mcp-config-radar
python -m pip install .
```

不安装命令入口时也可以直接运行：

```bash
python -m mcp_config_radar .
```

## 快速开始

运行仓库自带的基础示例：

```bash
mcp-config-radar examples/project
```

真实运行输出：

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

也可以运行覆盖 **Antigravity**、**Codex**（TOML）、**Cursor** 和 **VS Code**（JSONC）的多客户端示例：

```bash
mcp-config-radar examples/multi-client
```

真实运行输出：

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

## 检测规则码

| 规则码 | 级别 | 说明 |
| --- | --- | --- |
| `MCP001` | `error` | 文件不可读、重复 JSON 键、无效 JSON/JSONC/TOML 或非法服务器映射 |
| `MCP201` | `warning` | 同名服务器在不同客户端之间存在配置差异（仅报告差异字段名） |
| `MCP301` | `warning` | `--expect` 指定的客户端缺少该服务器定义 |
| `MCP401` | `warning` | 疑似硬编码敏感凭证（仅报告 `env.KEY`、`headers.NAME`、`url`、`args[i]` 位置，不输出值） |
| `MCP402` | `warning` | 服务器定义不完整或存在冲突（例如缺少 `command`/`url`、两者同时设置或 `args` 非字符串列表） |
| `MCP403` | `warning` | 同客户端不同作用域（如项目配置与 `--user` 用户配置）之间存在配置冲突 |

## 支持的配置位置

项目扫描会遍历项目目录并跳过 `.git`、`node_modules`、`.venv`、`vendor`、`dist` 等目录。

| 客户端 | 项目配置 | `--user` 用户配置 |
| --- | --- | --- |
| Claude Code | `.mcp.json` | `~/.claude.json` |
| Codex | `.codex/config.toml` | `$CODEX_HOME/config.toml` / `~/.codex/config.toml` |
| Antigravity | `.agents/mcp_config.json` | `~/.gemini/config/mcp_config.json` |
| Cursor | `.cursor/mcp.json` | `~/.cursor/mcp.json` |
| VS Code | `.vscode/mcp.json`（支持 JSON/JSONC） | 按操作系统确定的 `Code/User/mcp.json` |
| Gemini CLI | `.gemini/settings.json` | `~/.gemini/settings.json` |
| Claude Desktop | — | 按操作系统确定的 `claude_desktop_config.json` |
| Windsurf | — | `~/.codeium/windsurf/mcp_config.json` |

只有指定 `--user` 时才会读取用户级配置；其他路径可通过 `--config PATH` 显式传入。

## 常用示例

### 加入用户级配置

```bash
mcp-config-radar . --user
```

### 指定必须包含服务器的客户端

```bash
mcp-config-radar . --expect cursor,vscode,codex
```

### 忽略已知差异

```bash
mcp-config-radar . --ignore-server local-dev --ignore-field env
```

### 输出 JSON、Markdown 与 SARIF 报告

```bash
mcp-config-radar . --format json > mcp-config-radar.json
mcp-config-radar . --format markdown >> "$GITHUB_STEP_SUMMARY"
mcp-config-radar . --format sarif > mcp-config-radar.sarif
```

GitHub Actions 集成方式见 [examples/ci/mcp-config-radar.yml](examples/ci/mcp-config-radar.yml)。

### 控制 CI 退出码策略

- `--fail-on drift`（默认）：当存在 `MCP201`、`MCP301` 或 `MCP403` 时返回 `1`。
- `--fail-on any`：存在 `MCP401` 或 `MCP402` 规范/安全告警时也返回 `1`。
- `--fail-on never`：不因告警返回 `1`（若存在 `MCP001` 解析错误仍返回 `2`）。

## 隐私与安全

- 只读扫描：不会修改配置文件、执行服务器命令或访问远程端点。
- 配置值仅在内存中比对，不会写入任何报告格式。
- 默认不读取个人主目录配置，需显式传入 `--user`。
- 安全漏洞请遵循 [SECURITY.md](SECURITY.md) 中的私密披露方式。

## 相近项目

- [`mcp-sync`](https://github.com/zweiklang/mcp-sync)：在多个客户端之间同步写入 MCP 配置。
- [`mcp-doctor`](https://github.com/realwigu/mcp-doctor)：服务器健康诊断、安全审计与性能基准测试。
- [`mcp-config-doctor`](https://github.com/aolingge/mcp-config-doctor)：单个配置文件的校验与接入诊断。
- [`egao1980/mcp-parity`](https://github.com/egao1980/mcp-parity)：测试不同 SDK 之间的 MCP 协议互通性。

## 文档与规范

- [故障排查与 FAQ](docs/TROUBLESHOOTING.md)
- [路线图](ROADMAP.md)
- [更新日志](CHANGELOG.md)
- [参与贡献](CONTRIBUTING.md)
- [行为准则](CODE_OF_CONDUCT.md)

## 许可证

MIT，详见 [LICENSE](LICENSE)。
