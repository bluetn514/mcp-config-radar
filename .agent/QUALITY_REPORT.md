# Quality Report

**Verified on:** 2026-12-15 (`mcp-config-radar 0.2.0`, Windows 11, Python 3.12.10)

## Summary

| Check | Command | Result |
| --- | --- | --- |
| Linter | `ruff check .` | **Passed** (`0` errors) |
| Unit / Integration / Security Tests | `pytest -v --cov=mcp_config_radar --cov-report=term-missing --cov-fail-under=85` | **Passed** (`35 passed, 1 skipped` in `0.72s`) |
| Branch Coverage | `pytest --cov=mcp_config_radar` | **90.94%** (Target: `>= 85%`) |
| Package Build | `python -m build --no-isolation` | **Passed** (wheel + sdist built) |
| Distribution Metadata Check | `twine check dist/*` | **Passed** (`PASSED` for `.whl` and `.tar.gz`) |
| CLI Smoke Tests | `mcp-config-radar examples/project`, `examples/multi-client` (`text`, `json`, `sarif`, `markdown`) | **Passed** (expected exit code `1` on sample drift, `0` leaks) |

## Module Coverage Breakdown

- `mcp_config_radar/__init__.py`: 100%
- `mcp_config_radar/models.py`: 100%
- `mcp_config_radar/discovery.py`: 98%
- `mcp_config_radar/cli.py`: 95%
- `mcp_config_radar/loader.py`: 93%
- `mcp_config_radar/report.py`: 92%
- `mcp_config_radar/compare.py`: 85%
- `mcp_config_radar/__main__.py`: 0% (`if __name__ == "__main__":` entrypoint, 2 statements)

## Known Limitations / Notes
- `test_discover_skips_symlinks` skipped on non-elevated Windows host (`OSError` creating symlink); runs automatically on Linux/macOS in GitHub Actions CI.
- Cross-OS CI (`.github/workflows/ci.yml`) is ready and will execute on `ubuntu-latest`, `windows-latest`, and `macos-latest` once pushed to GitHub.
