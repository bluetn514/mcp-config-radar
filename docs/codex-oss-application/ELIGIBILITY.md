# Codex for Open Source — Eligibility & Gap Assessment

**Target Program:** OpenAI Codex for Open Source (`https://openai.com/form/codex-for-oss/`)  
**Target Repository:** `https://github.com/bluetn514/mcp-config-radar`  
**PyPI Package:** `https://pypi.org/project/mcp-config-radar/`  
**Assessment Date:** 2026-12-15

## Official Program Overview (Verified)

OpenAI's **Codex for Open Source** program supports core maintainers of open-source projects on a rolling, case-by-case basis. Benefits may include:
1. **Six months of ChatGPT Pro** (including Codex) for coding, code review, issue triage, and maintenance.
2. **Codex Security** (conditional access for core maintainers on qualified repositories).
3. **API Credits** (Codex Open Source Fund) for automated OSS workflows such as PR reviews and releases.

## Item-by-Item Eligibility Evaluation

| Criterion | Requirement | Current Status | Evidence / Honest Gap |
| --- | --- | --- | --- |
| **1. Maintainer Status** | Core maintainer / admin with write access to a public OSS repo | **Met** | `bluetn514` is the repository owner and primary maintainer. |
| **2. Open Source License** | Public repository with standard OSI-approved license | **Met** | Public GitHub repository under the **MIT License** (`LICENSE`). |
| **3. ChatGPT Account** | Valid ChatGPT account to link the grant | **Applicant Action** | To be provided privately by `bluetn514` in the submission form. |
| **4. Active Maintenance** | Verifiable commit, CI, and release activity | **Met (Early cadence)** | `v0.2.0` and `v0.2.1` released on GitHub; 9/9 cross-OS CI matrix passing; PyPI Trusted Publishing live (`0.2.1`). Multi-month external maintenance history is still young. |
| **5. Ecosystem Importance & Usage** | Adoption signals (downloads, dependents, stars, community use) or compelling ecosystem role | **Early / Insufficient (Honest Gap)** | Currently **1 star, 0 forks, 0 external issues/PRs**, and PyPI `0.2.1` was just published on 2026-12-15. OpenAI allows projects without traditional metrics to explain their ecosystem role, though external adoption is not yet established. |

## Honest Conclusion

- **Engineering & Distribution Readiness** (tests, security invariants, cross-OS CI, docs, GitHub Releases, PyPI package) is **complete**.
- **Application Competitiveness** remains **early-stage** until external directory listings, community feedback, and real user adoption accumulate.
