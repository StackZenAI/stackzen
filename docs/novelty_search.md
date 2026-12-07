# Novelty Search Log — StackZenAI (Batch CSM-C04)

- **Search Date:** 06-12-2026
- **Databases Searched:** Google Scholar, arXiv, ACL Anthology
- **Project:** StackZenAI — A Conflict-Aware AI Intelligence Platform for Engineering & Organizational Knowledge

---

## 1. Exact Search Queries
1. `"code documentation conflict" RAG`
2. `"multi-agent" "knowledge conflict" software repository`
3. `"calibrated source trust" RAG`
4. `"temporal knowledge graph" "contradiction detection" retrieval augmented generation`

---

## 2. Comparison of Closest Prior Work

| Paper | Venue / Year | What It Does | What It Leaves Open for StackZenAI |
| :--- | :--- | :--- | :--- |
| **Wang et al., *MADAM-RAG: Retrieval-Augmented Generation with Conflicting Evidence*** (Base Paper) | arXiv:2504.13079 (2025) | Runs multi-agent per-source LLM debate across $T$ rounds followed by an aggregator on open-domain QA conflicts (RAMDocs). | Treats passages as flat, timeless prose; runs expensive LLM debate on every query without deterministic structural pre-filtering, source-type trust priors, or Git timestamps. |
| **Wang et al., *Astute RAG*** | arXiv:2410.07176 (2024) | Consolidates internal LLM memory and external retrieved passages by reliability to resolve conflicts. | Targets single-answer resolution rather than disclosing both conflicting claims with exact provenance (`file:line` / doc section). |
| **Su et al., *ConflictBank*** | NeurIPS 2024 (arXiv:2408.12076) | Benchmarks LLM behavior under temporal, misinformation, and semantic conflicts in general knowledge. | Lacks software-engineering or organizational repository benchmarks and commit-level drift causes. |
| **Choi et al., *CARE: Conflict-Aware Soft Prompting for RAG*** | EMNLP 2025 (arXiv:2508.15253) | Trains a LoRA context assessor on a frozen LLM to score context reliability. | Addresses *context-vs-model-memory* conflict, not *inter-context* conflict between competing engineering/operational sources. |

---

## 3. Verdict
We found no published work that combines **deterministic AST/schema structural pre-filtering**, **Git commit-lag temporal provenance**, and **calibrated source-trust dual-claim disclosure** for codebases and organizational knowledge repositories (specs, ADRs, runbooks).
