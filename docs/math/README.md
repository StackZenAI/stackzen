# Math Notebook — StackZenAI (Batch CSM-C04)

**Base Paper:** Wang et al., *Retrieval-Augmented Generation with Conflicting Evidence (RAMDocs / MADAM-RAG)*, arXiv:2504.13079 (2025).

---

## §1. Notation Table (Owner: 23BQ1A42F9 — Shaik Abdul Kareem)

| Symbol | Meaning | Shape / Domain |
| :--- | :--- | :--- |
| $q$ | User engineering or operational query | Token sequence |
| $d_i$ | Retrieved evidence chunk $i$ | Text / AST snippet |
| $s_i$ | Source type of chunk $d_i$ | $s_i \in \{\text{code}, \text{spec}, \text{ADR}, \text{runbook}, \text{chat}\}$ |
| $\Delta t_i$ | Commit lag between code symbol and doc claim | $\Delta t_i \in \mathbb{R}_{\ge 0}$ (commits or days) |
| $G = (V, E, \tau)$ | Typed Temporal Knowledge Graph | Vertices $V$, typed edges $E$, timestamps $\tau$ |
| $C_k$ | Top-$k$ retrieved evidence set | $|C_k| = k$ |
| $c_{ij}$ | Pairwise contradiction score between $(d_i, d_j)$ | $c_{ij} \in [0, 1]$ |
| $w_{\text{cal}}(s_i, \Delta t_i)$ | Calibrated source trust weight | $w_{\text{cal}} \in [0, 1]$ |

---

## §2. Formal Problem Statement (Owner: 23BQ1A42F9 — Shaik Abdul Kareem)
- **Task:** Given query $q$ and retrieved evidence set $C_k$, detect pairwise inter-context contradictions $c_{ij} > \theta$, estimate calibrated source reliability $w_{\text{cal}}(s_i, \Delta t_i)$, and generate a dual-claim disclosure response $y$ with provenance citations.
- **Data Assumptions:** Sources are non-i.i.d., heterogeneous (executable code vs. markdown/OpenAPI/runbooks), and non-stationary (code evolves via Git commits while docs lag).
- **Metrics:** Contradiction Recall & Precision, Expected Calibration Error ($\text{ECE}$), and blind user helpfulness rate.
- **Measurable Hypothesis:** StackZenAI achieves $\ge 80\%$ contradiction recall on git-mined + injected pairs, reduces $\text{ECE}$ by $\ge 0.06$ over uniform MADAM-RAG, and achieves $\ge 70\%$ blind user preference.

---

## §3. Baseline Pipeline Foundations (Level 1)

### Stage 1: Typed Temporal Knowledge Graph (Owner: 23BQ1A42F9 — Shaik Abdul Kareem)
- **Role:** Parse code ASTs and docs into linked nodes with commit timestamps ($R \rightarrow G = (V, E, \tau)$).
- **Equations:**
  $$\text{deg}(v) = |\{u \in V : (u, v) \in E\}|, \qquad r_{\text{rec}}(v) = \exp(-\lambda \cdot \Delta t_v)$$
  $$\text{Link}(c_{\text{doc}}, v_{\text{code}}) = \mathbb{I}[\text{sym}(c_{\text{doc}}) = \text{name}(v_{\text{code}})] \cdot \cos(\mathbf{e}_{\text{doc}}, \mathbf{e}_{\text{code}})$$
- **Number Check:** If a doc lags code by $\Delta t_v = 10$ commits and $\lambda = 0.05$, then $r_{\text{rec}}(v) = e^{-0.5} \approx 0.607$.

### Stage 2: Hybrid Retrieval & Graph Expansion (Owner: 23BQ1A42F3 — Sam Brandon Valaparla)
- **Role:** Retrieve top-$k$ chunks using sparse + dense Reciprocal Rank Fusion ($q \rightarrow C_k$).
- **Equations:**
  $$S_{\text{RRF}}(d) = \frac{1}{60 + r_{\text{BM25}}(d)} + \frac{1}{60 + r_{\text{dense}}(d)}$$
  $$\text{Recall}@k = \frac{|C_k \cap G_q|}{|G_q|}, \qquad \text{MRR} = \frac{1}{|Q|} \sum_{q \in Q} \frac{1}{\text{rank}_q}$$
- **Number Check:** A chunk ranked #1 by BM25 and #3 by dense retrieval receives $S_{\text{RRF}} = \frac{1}{61} + \frac{1}{63} = 0.0164 + 0.0159 = 0.0323$.

### Stage 3: Baseline MADAM-RAG Multi-Agent Debate (Owner: 23BQ1A42D9 — Pendikatla Sri Ramakanth)
- **Role:** Run $T$ debate rounds across $k$ per-source agents ($C_k \rightarrow \{a_i^{(T)}\}_{i=1}^k$).
- **Equations (Wang et al., 2025, §3):**
  $$a_i^{(1)} = \text{LLM}_{\text{agent}}(q, d_i)$$
  $$a_i^{(t)} = \text{LLM}_{\text{agent}}\left(q, d_i, \{a_j^{(t-1)}\}_{j \neq i}\right), \quad t = 2, \dots, T$$
- **Number Check:** For $k = 5$ chunks and $T = 3$ rounds, baseline MADAM-RAG executes $5 \times 3 = 15$ agent LLM calls per query.

### Stage 4: Baseline Aggregation & Calibration Metric (Owner: 23BQ1A42E0 — Pentela Karthikeya)
- **Role:** Aggregate debate outputs into final response $y$ and evaluate confidence calibration.
- **Equations (Guo et al., 2017):**
  $$y_{\text{base}} = \text{LLM}_{\text{agg}}\left(q, \{a_1^{(T)}, \dots, a_k^{(T)}\}\right)$$
  $$\text{ECE} = \sum_{m=1}^{M} \frac{|B_m|}{N} \left|\text{acc}(B_m) - \text{conf}(B_m)\right|$$
- **Number Check:** If bin $B_1$ contains $20\%$ of queries ($|B_1|/N = 0.20$) with mean confidence $0.85$ and empirical accuracy $0.65$, its ECE contribution is $0.20 \times |0.65 - 0.85| = 0.04$.

---

## §4. Checkpoint 1: The Delta (Owner: 23BQ1A42D9 — Pendikatla Sri Ramakanth)

### Baseline Pipeline Composition
$$y_{\text{base}} = \text{LLM}_{\text{agg}}\Big(q,\; \text{Debate}_T\big(\text{Retrieve}_k(q)\big)\Big)$$

### StackZenAI Pipeline Composition (Delta)
$$y_{\text{ours}} = \text{Disclose}\Big(q,\; \text{Debate}_T\big(\text{Retrieve}_k(q)\big),\; \mathbf{Detect_{\text{struct+NLI}}(C_k)},\; \mathbf{w_{\text{cal}}(s_i, \Delta t_i)}\Big)$$
where:
$$w_{\text{cal}}(s_i, \Delta t_i) = \text{IsoCal}\Big(\sigma\big(\beta_0 + \beta_s \cdot \mathbf{e}_{\text{source}}(s_i) - \beta_t \cdot \log(1 + \Delta t_i)\big)\Big)$$

### Level-2 Justification
- **Removing the delta** ($\text{Detect} = \emptyset$, $w_{\text{cal}} = 1/k$, single-answer $\text{LLM}_{\text{agg}}$) recovers baseline MADAM-RAG identically.
- **Retained components:** Hybrid RRF is kept to capture exact code identifiers alongside prose; per-source agents are kept so conflicting documents cannot blend silently in a single context window.

---

## §5. Checkpoints 2, 3 & 4 (Owner: 23BQ1A42E0 — Pentela Karthikeya)

### Checkpoint 2: Mechanism & Dated Prediction (GitHub Issue #14, 07-12-2026)
- **Mechanism:** Deterministic AST/schema rules ($c_{\text{struct}} = \mathbb{I}[\text{Sig}(d_{\text{code}}) \neq \text{Sig}(d_{\text{doc}})]$) catch structural mismatches at zero LLM cost before debate; isotonic trust weights decay stale docs smoothly via $\log(1 + \Delta t_i)$ while disclosing both claims.
- **Predictions:**
  1. Structural rules catch **45–60%** of signature/route conflicts with **$\ge 95\%$** precision and 0 LLM tokens.
  2. Calibrated trust reduces $\text{ECE}$ by **$\ge 0.06$** over uniform MADAM-RAG.
  3. Combined detector achieves **$\ge 80\%$** recall on the curated benchmark.
- **Doubt-If Condition:** False-positive rate of AST rules exceeds $15\%$, or $\text{ECE}$ fails to beat a static heuristic ("always trust code").

### Checkpoint 3: Hand-Derived Cost Comparison ($k=5, T=3$)
- **LLM Calls Formula:** $\text{Calls} = 1 + (1 - p_{\text{struct}})(k \cdot T + 1)$.
  - Baseline: $5 \times 3 + 1 = 16$ LLM calls/query.
  - Ours (at $p_{\text{struct}} = 0.50$): $1 + 0.5(16) = 9$ LLM calls/query (**$-43.8\%$**).
- **Parameters:** $+6$ logistic parameters + isotonic bins ($+0.0001\%$).
- **Memory (10k chunks, 768d):** $10{,}000 \times 768 \times 4\text{ B} = 30.7\text{ MB}$ baseline $+ 4.2\text{ MB}$ graph metadata ($+13.7\%$).

### Checkpoint 4: Carry-Over ($X \rightarrow Y$)
- **From $X$ (Open-domain Wikipedia QA):** Flat prose, equal source reliability, timeless facts, single-answer synthesis.
- **To $Y$ (Typed Engineering & Operational Repos):** ASTs + OpenAPI/ADRs/runbooks, asymmetric authority, Git commit history, dual-claim disclosure.
