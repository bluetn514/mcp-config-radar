## Summary

Describe what this pull request changes and why.

## Checklist

- [ ] Read-only behavior preserved (no server execution, no network calls, no config writes)
- [ ] Reports remain value-free (no args, env values, URL credentials, or header values printed)
- [ ] If adding a client adapter, official docs and sanitized examples are included
- [ ] Tests pass locally (`pytest --cov=mcp_config_radar`)
- [ ] Linter passes (`ruff check .`)
