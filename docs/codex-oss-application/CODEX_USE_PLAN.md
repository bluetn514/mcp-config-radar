# 6-Month Codex & ChatGPT Pro Usage Plan

If awarded six months of ChatGPT Pro (with Codex) under the **Codex for Open Source** program, access will be used directly to maintain and grow `mcp-config-radar` across five concrete workstreams:

## Months 1–2: Release Stabilization & Real-User Onboarding
- Publish `v0.2.0` to GitHub Releases and PyPI (`pip install mcp-config-radar` / `uvx mcp-config-radar`).
- Use Codex to triage early user issues, review incoming bug reports (especially Windows/macOS path edge cases), and maintain zero-regression canary secret-safety tests.

## Months 3–4: Client Adapter Tracking & Schema Evolution
- AI coding clients (Codex CLI, Claude Code, Cursor, VS Code, Gemini CLI, Antigravity, Zed, Roo Code) frequently update their MCP configuration schemas.
- Use Codex to audit vendor documentation diffs, build sanitized test fixtures, and implement backward-compatible adapter updates without breaking existing CI users.

## Months 5–6: Safe Remediation Preview & CI Ecosystem Integration
- Design and thoroughly test a read-only `--diff` / migration preview mode (e.g., translating a canonical server definition into Codex TOML `[mcp_servers]` vs JSON clients), plus a composite GitHub Action for PR drift summaries.
- Use Codex for automated PR code review, security auditing (ensuring no secret leakage across new output formats or error paths), and cross-platform regression verification.
