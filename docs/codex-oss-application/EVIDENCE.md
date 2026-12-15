# Verifiable Evidence Inventory

All facts below were directly verified from the GitHub API, PyPI JSON API, repository files, and test/CI runs on **2026-12-15**.

## Live Repository & Package Snapshot
- **GitHub Repository**: https://github.com/bluetn514/mcp-config-radar
- **Visibility / License**: Public / MIT (`LICENSE`)
- **PyPI Package**: https://pypi.org/project/mcp-config-radar/ (live at `0.2.1` via Trusted Publishing OIDC, verified at `https://pypi.org/pypi/mcp-config-radar/json`)
- **GitHub Releases**:
  - `v0.2.1`: https://github.com/bluetn514/mcp-config-radar/releases/tag/v0.2.1 (wheel + sdist assets attached)
  - `v0.2.0`: https://github.com/bluetn514/mcp-config-radar/releases/tag/v0.2.0 (wheel + sdist assets attached)
- **Community Metrics (as of 2026-12-15 baseline)**: 1 star, 0 forks, 0 external open issues/PRs; GitHub Discussions enabled; ecosystem PR submitted at https://github.com/RoggeOhta/awesome-codex-cli/pull/777

## Engineering & CI Verification
- **GitHub Actions CI**:
  - Run `49481428780` (`success`): all 9 matrix jobs (`ubuntu-latest`, `windows-latest`, `macos-latest` × Python `3.11`, `3.12`, `3.13`) passed (`ruff check .`, `pytest` with coverage, `python -m build`, `twine check dist/*`, and SARIF dogfooding).
  - Run `49484232531` (`success`): verified `0.2.1` across CI matrix.
- **GitHub Actions Release (`49484247797`)**: `build`, `github-release`, and `publish-pypi` all `success`.
- **Local Test & Coverage Verification**: `ruff check .` passed (`0` errors); `pytest` passed (`35 passed, 1 skipped` on non-elevated Windows symlink test) with **90.94%** branch coverage (`>= 85%` threshold).
- **Documentation & Governance**: `README.md`, `README.zh-CN.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `ROADMAP.md`, `CHANGELOG.md`, `docs/TROUBLESHOOTING.md`, `.github/ISSUE_TEMPLATE/*`, `.github/PULL_REQUEST_TEMPLATE.md`.

## Honest Gap Note
While engineering quality, CI, GitHub Releases, and PyPI distribution are now live and verified, external community adoption (PyPI downloads, stars, dependents, external issues/PRs) is still just starting. Do not overstate adoption metrics when submitting `APPLICATION_DRAFT.md`.
