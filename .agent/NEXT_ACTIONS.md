# Next Actions

1. **Confirm GitHub Actions CI & Release**: Verify runs `49481428780` (CI) and `49481474068` (Release `v0.2.0`) finish green on GitHub.
2. **PyPI Publishing (Action 3)**: Configure PyPI Trusted Publishing (OIDC) for `bluetn514/mcp-config-radar` on `pypi.org` (or set `TWINE_USERNAME=__token__` + `TWINE_PASSWORD` locally) and publish `0.2.0`.
3. **Ecosystem PRs (Action 4)**: Install and authenticate `gh` CLI (`winget install GitHub.cli` + `gh auth login`) or submit the prepared entries in `docs/ECOSYSTEM_SUBMISSIONS.md` via browser.
4. **Codex for Open Source Application (Phase 5)**: After `v0.2.0`, PyPI, and initial external feedback are live, complete `[FILL IN]` fields in `docs/codex-oss-application/APPLICATION_DRAFT.md` and submit at `https://openai.com/form/codex-for-oss/`.
