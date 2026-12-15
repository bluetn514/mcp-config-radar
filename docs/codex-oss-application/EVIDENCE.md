# Verifiable Evidence Inventory

All facts below were directly verified from the GitHub API, repository files, and local test/build runs on **2026-12-15**.

## Remote Repository Snapshot (GitHub API, before local `0.2.0` push)
- **URL**: https://github.com/bluetn514/mcp-config-radar
- **Visibility / License**: Public / MIT (`LICENSE`)
- **Stars**: 1
- **Forks**: 0
- **Open Issues / PRs**: 0 / 0
- **Published GitHub Releases**: 0
- **Remote Commits**: 3 (`37fd1fe`, `c6720f5`, `025fee1`, all on 2026-09-25 by `bluetn514`)
- **PyPI Package**: Not yet published (prepared in `pyproject.toml` + `.github/workflows/release.yml`)

## Local Engineering Verification (`0.2.0` on `main`, pre-push)
- **Lint (`ruff check .`)**: Passed (`0` errors)
- **Test Suite (`pytest -v --cov=mcp_config_radar --cov-report=term-missing --cov-fail-under=85`)**: `35 passed, 1 skipped` (symlink test skipped on non-elevated Windows host)
- **Branch Coverage**: **90.94%** across `mcp_config_radar/`
- **Reproducible Build & Metadata Check**: `python -m build --no-isolation` and `twine check dist/*` passed for `mcp_config_radar-0.2.0.tar.gz` and `mcp_config_radar-0.2.0-py3-none-any.whl`
- **CI Workflows Added**: `.github/workflows/ci.yml` (Ubuntu/Windows/macOS × Python 3.11/3.12/3.13) and `.github/workflows/release.yml` (tag-triggered wheel/sdist build & release)
- **Documentation & Governance**: `README.md`, `README.zh-CN.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `ROADMAP.md`, `CHANGELOG.md`, `docs/TROUBLESHOOTING.md`, `.github/ISSUE_TEMPLATE/*`, `.github/PULL_REQUEST_TEMPLATE.md`

## Honest Gap Note
Do not submit `APPLICATION_DRAFT.md` claiming PyPI downloads, active CI history, or community adoption until the `0.2.0` commit is pushed, CI passes on GitHub Actions, `v0.2.0` is released, and real external usage exists.
