# Codex for Open Source — Eligibility & Gap Assessment

**Target Program:** OpenAI Codex for Open Source (`https://openai.com/form/codex-for-oss/`)  
**Target Repository:** `https://github.com/bluetn514/mcp-config-radar`  
**Assessment Date:** 2026-12-15

## Official Program Overview (Verified)

OpenAI's **Codex for Open Source** program supports core maintainers of open-source projects on a rolling, case-by-case basis. Benefits may include:
1. **Six months of ChatGPT Pro** (including Codex) for coding, code review, issue triage, and maintenance.
2. **Codex Security** (conditional access for core maintainers on qualified repositories).
3. **API Credits** (Codex Open Source Fund) for automated OSS workflows such as PR reviews and releases.

## Item-by-Item Eligibility Evaluation

| Criterion | Requirement | Current Status | Evidence / Honest Gap |
| --- | --- | --- | --- |
| **1. Maintainer Status** | Core maintainer / admin with write access to a public OSS repo | **Met** | `bluetn514` is the repository owner and sole committer (`37fd1fe`, `c6720f5`, `025fee1` + local `0.2.0` work). |
| **2. Open Source License** | Public repository with standard OSI-approved license | **Met** | Public GitHub repository under the **MIT License** (`LICENSE`). |
| **3. ChatGPT Account** | Valid ChatGPT account to link the grant | **Applicant Action** | To be provided privately by `bluetn514` in the submission form. |
| **4. Active Maintenance** | Verifiable, ongoing commit/release/triage activity | **Partially Met (Local ready, remote stale)** | Remote `main` currently shows 3 commits on 2026-09-25 and 0 releases. Pushing `0.2.0`, enabling CI, and publishing `v0.2.0` closes the engineering/release gap, though multi-month external cadence is still young. |
| **5. Ecosystem Importance & Usage** | Adoption signals (downloads, dependents, stars, community use) or compelling ecosystem role | **Insufficient (Honest Gap)** | Currently **1 star, 0 forks, 0 open issues, 0 PyPI downloads, 0 dependents**. OpenAI allows projects without traditional metrics to explain their unique ecosystem role, but current real-world adoption is not yet established. |

## Honest Conclusion

- **Engineering readiness** (tests, security invariants, CI, docs, reproducible builds) is ready once `0.2.0` is pushed and tagged.
- **Application competitiveness** is currently **early-stage / weak** due to zero external users and zero PyPI/release history. Submitting **after** pushing `0.2.0`, publishing on PyPI, and gathering genuine early community usage/feedback is strongly recommended over applying immediately with 1 star and 0 releases.
