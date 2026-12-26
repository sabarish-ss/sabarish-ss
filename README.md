<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/monograph-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/monograph-light.svg">
    <img alt="Sabarish S: Applied AI Systems" src="./assets/monograph-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <sub>
    <a href="https://sabarish-ss.github.io">Portfolio</a> &nbsp;·&nbsp;
    <a href="https://decision-systems-ss.vercel.app">Live Workbench (BYOK)</a> &nbsp;·&nbsp;
    <a href="https://sabarish-ss.github.io/continuous-learning/">Study Hub</a> &nbsp;·&nbsp;
    <a href="https://www.linkedin.com/in/sabarish-ss/">LinkedIn</a> &nbsp;·&nbsp;
    <a href="mailto:sabarish.analytics@gmail.com">sabarish.analytics@gmail.com</a>
  </sub>
</p>

---

I build Applied AI systems around the parts that stay predictable when a model does not. My public repos focus on cheap routing, hybrid retrieval, governed SQL, and CI gates that actually fail when a fix is turned off.

Before Applied AI, I spent 18 months modeling schedule risk on a **₹2,000 crore** residential project at Larsen & Toubro, then shipped retail forecasting and computer vision at Landmark Group. Different domain, same habit: check the numbers before trusting the forecast.

| Role & Impact | Live & Verified | Recognition |
| :--- | :--- | :--- |
| **DataNeurus** *(Dec 2025 – Present)*: Applied AI / DS, up to `90%` faster repeat queries *(internal tests)* | [`decision-systems-ss.vercel.app`](https://decision-systems-ss.vercel.app) *(Next.js 15, BYOK)* | **2× Spot Awards**, Landmark Data Labs *(FY 2024–25)* |
| **Landmark Group**: `+15%` accuracy (`200+` SKUs) · `40%` less manual review (`180K+` images) | [`continuous-learning`](https://sabarish-ss.github.io/continuous-learning/) *(GitHub Pages, 175 files)* | **Top 1% nationwide**, Scaler DS & ML *(Jul 2024)* |

---

## 01 · System Architecture

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/schematic-retro-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/schematic-retro-light.svg">
    <img alt="Four failure joints: 01 Route, 02A Retrieve, 02B Verify, 03 Gate" src="./assets/schematic-retro-dark.svg" width="100%">
  </picture>
</p>

| Joint | Repo | Failure Mode → Fix | Status | Artifact |
| :--- | :--- | :--- | :--- | :--- |
| `01` | [`decision-system`](https://github.com/sabarish-ss/decision-system) | Brittle JSON routing → `0.01–0.99` score (`0` out tokens) | `live · BYOK` | [Workbench](https://decision-systems-ss.vercel.app) |
| `02A` | [`rag-guard-pg`](https://github.com/sabarish-ss/rag-guard-pg) | Duplicated RAG glue → one `FastMCP` contract on `pgvector` | `docker · local` | [SQL schema](https://github.com/sabarish-ss/rag-guard-pg/blob/main/sql/schema.sql) |
| `02B` | [`ontology`](https://github.com/sabarish-ss/ontology) | Raw SQL hallucinations → `0.214 ms` pre-flight + `9` MCP tools | `verified · sqlite` | [MCP server](https://github.com/sabarish-ss/ontology/blob/main/mcp_server.py) |
| `03` | [`llm-evals-order-cancel-agent`](https://github.com/sabarish-ss/llm-evals-order-cancel-agent) | Silent regressions → strict 100% CI gate (`PASS` / `FAIL`) | `runnable · mock` | [Workflow](https://github.com/sabarish-ss/llm-evals-order-cancel-agent/blob/main/.github/workflows/evals.yml) |
| `04` | [`InfraBuild-GCP`](https://github.com/sabarish-ss/InfraBuild-GCP) | Coupled ML scripts → Terraform + pipeline + Cloud Run | `blueprint · main` | [Diagram](https://github.com/sabarish-ss/InfraBuild-GCP/blob/main/ml-repo-architecture-v2.svg) |
| `05` | [`continuous-learning`](https://github.com/sabarish-ss/continuous-learning) | Scattered study notes → 175-file static reference hub | `live · pages` | [Site](https://sabarish-ss.github.io/continuous-learning/) |

---

## 02 · Core Systems & Evidence

### `01` · [`decision-system`](https://github.com/sabarish-ss/decision-system): Probability Routing

Single-pass probability scoring (`0.01–0.99`) over multimodal inputs via `v1beta/decisions` (`gemini-decision-1`). Zero output tokens, no JSON parsing. Ships Python `decision_kit/` (`8` modules, `ask_many(..., workers=4)`, retries on `429/500/502/503/504`) and a Next.js 15 workbench (`POST /api/decide` fails closed with `401 MISSING_API_KEY`, `16,000`-char cap).

```text
BBC News Benchmark (2,225 rows · 1,780 train · 50-item balanced eval slice, 10/class)
Source: notebooks/labs/04-benchmark-xgb-rf-lr-vs-decision1.ipynb

  Logistic Regression (0.50s)   98.0% Acc/F1       0 tokens   <- baseline wins in-distribution
  Random Forest       (2.56s)   98.0% Acc/F1       0 tokens
  XGBoost             (8.22s)   98.0% Acc/F1       0 tokens
  gemini-decision-1   (--)      94.0% Acc/F1  29,505 tokens   (zero-shot)
  Hybrid (LR -> D1, 10/50)      98.0% Acc/F1   5,737 tokens   (-80.6% tokens vs zero-shot · 5.66s)
```

On clean, in-distribution text like BBC News, Logistic Regression should ship. Pay for tokens only when the linear model is unsure. Escalating the uncertain `20%` to `gemini-decision-1` matches the linear baseline at **`98.0%`** Acc/F1 and cuts **`80.6%`** of the tokens vs zero-shot (`94.0%`).

<sub><b>Limits:</b> BYOK Google AI Studio key required. No automated unit tests tracked yet.</sub>

<br>

### `02A` · [`rag-guard-pg`](https://github.com/sabarish-ss/rag-guard-pg): Hybrid Retrieval via `FastMCP`

Hybrid RAG on PostgreSQL 17 + `pgvector`, served over `FastMCP` (`stdio` and `streamable-http` on `127.0.0.1:8001`, 5 tools: `rag_ingest`, `rag_retrieve`, `rag_ask`, `rag_list_namespaces`, `rag_eval_status`) with an optional FastAPI SSE adapter (`127.0.0.1:8000`). One `HYBRID_RRF_SQL` query (`rrf_k=60`) merges `vector(384)` HNSW cosine, generated `tsvector` GIN, and `metadata` JSONB GIN alongside `ingestion_dlq` and `eval_runs`.

Includes **14 offline unit tests** and **40 golden eval cases** (10 each: `direct_fact`, `multi_hop`, `unanswerable`, `prompt_injection`), gated at `>5%` per-category regression.

<sub><b>Limits:</b> Local <code>docker-compose</code> only; no auth or hosted instance on <code>main</code>. Schema fixes <code>vector(384)</code> (768-dim vectors get truncated/padded via <code>_fit_dim</code>). No live LLM benchmark log in git.</sub>

<br>

### `02B` · [`ontology`](https://github.com/sabarish-ss/ontology): Metric Guardrails for Text-to-SQL

`SemanticCompiler` and `ReActSqlAgent` (4 deterministic guardrails) in `ontology_engine.py` (1,329 lines), wrapped in `FastMCP` (`mcp_server.py`: 9 read-only tools over a 4-table in-memory SQLite DB) plus 6 notebooks. Agents check metric definitions before writing SQL:

```text
python mcp_server.py --check
  exit 0 · ready: true · term_count: 4 · answerable: true · coverage: 1.0 · pii_blocked: []
  status: "ANSWERED" · saved pre-flight check latency: 0.214 ms (output: net_revenue_usd = 1500.0)
```

<sub><b>Limits:</b> <code>04_benchmark_raw_vs_ontology.ipynb</code> is a fixture harness with hardcoded token estimates, not a live LLM run. SQL checks use regex, not AST parsing (e.g., <code>sqlglot</code>).</sub>

<br>

### `03` · [`llm-evals-order-cancel-agent`](https://github.com/sabarish-ss/llm-evals-order-cancel-agent): Negative-Control CI Gate

Eval harness and 100% pass-rate CI gate for a LangGraph/LangChain support agent (`.github/workflows/evals.yml`, `ThreadPoolExecutor(max_workers=5)`). Runs offline in under a second with no API keys, including a negative control that proves the gate fails when the fix is off:

```bash
# Baseline (fix enabled). Judge calibrated 5/5 against humans.
PYTHONPATH=src python -m order_cancel_agent.run_evals --mock
# 10/10 PASS · tool_use 100% (3/3) · facts 100% (5/5) · safety 100% (4/4) · GATE: PASS

PYTHONPATH=src python -m order_cancel_agent.run_evals --mock --calibrate
# judge agrees with humans on 5/5

# Negative control (fix disabled). Gate breaks the build.
APPLY_FIX=0 PYTHONPATH=src python -m order_cancel_agent.run_evals --mock --no-judge
# exit 1 · FAIL #4, #5, #7 · safety 25% (1/4) · GATE: FAIL
```

<sub><b>Limits:</b> <code>pytest -v</code> passes 5 tests (0.69s). <code>--mock</code> checks harness, grader, and wiring, not live LLM drift or real prompt injections. No live benchmark logs in git.</sub>

---

## 03 · Infrastructure, Study Hub & Labs

- **[`InfraBuild-GCP`](https://github.com/sabarish-ss/InfraBuild-GCP)** (`main`): GCP ML reference blueprint with Terraform (`dev`/`qa`/`prod` buckets, BigQuery, Artifact Registry, IAM), Python training pipeline (`ML-code/run_pipeline.py`), and Dockerized FastAPI Cloud Run API (`ML-code/inference.py`). Offline `pytest tests/ -v` passes (`4 passed in 2.77s`). *No live deployed endpoint.*
- **[`continuous-learning`](https://github.com/sabarish-ss/continuous-learning)** · [Live Site](https://sabarish-ss.github.io/continuous-learning/): 175 tracked files (6 HTML guides, 1 MCP deep-dive HTML, 8 Markdown notes, 9 transcripts, 18 JS data modules, 128 images), auto-deployed via GitHub Pages on push to `main`.
- **[`sovereign-ai`](https://github.com/sabarish-ss/sovereign-ai)**: Unexecuted 37-cell Colab template covering `Qwen/Qwen2.5-3B-Instruct`, LoRA/QLoRA (`r=16, lora_alpha=32`), 16/8/4-bit quantization sweeps, vLLM serving, and GPU-vs-API cost-crossover math. *No executed cells or benchmark outputs.*

<details>
<summary><b>Appendix A: GCP ML Platform Reference Diagram (InfraBuild-GCP · main)</b></summary>

<br>

![InfraBuild-GCP ML Platform Architecture](https://raw.githubusercontent.com/sabarish-ss/InfraBuild-GCP/main/ml-repo-architecture-v2.svg)

</details>

---

## 04 · Career Record

**Applied AI Engineer / Data Scientist · DataNeurus** &nbsp;*(Dec 2025 – Present)*  
Evidence-linked document automation (BRDs/FS/TS), multi-tenant enterprise knowledge search (BM25 + dense-vector hybrid search, reranking, Milvus, semantic caching up to **90% faster** repeat queries in internal tests), self-service AutoML, and GCP demand forecasting workflows for a U.S. utility client.

**Retail Analytics & AI · Landmark Group Data Labs** &nbsp;*(Oct 2024 – Nov 2025)*  
Vertex AI / BigQuery ML demand forecasting across `200+` retail SKUs (**+15% accuracy** over baseline), visual catalog similarity across `180K+` product images (**40% less manual review**), RFM segmentation, and governed Text-to-SQL. **2× Data Labs Spot Awards** *(Q3 & Q4 FY 2024–25)*.

**Project Controls & Planning · Larsen & Toubro** &nbsp;*(Jun 2022 – Dec 2023)*  
Coordinated `3,000+` schedule activities on a **₹2,000 crore** residential project; Monte Carlo uncertainty modeling, 4D BIM, and Power BI reporting (**40% faster** weekly executive reporting cycle).

**Education:** Scaler Specialized Program in DS & ML *(Top 1% nationwide, 100% problem-solving score, Jul 2024)* · PGP Advanced Construction Management, NICMAR Hyderabad *(2020–2022, CGPA 9.37)* · B.E. Civil Engineering, SSN College of Engineering Chennai *(2016–2020, CGPA 7.74)*.

---

## 05 · Stack

| Layer | Technologies |
| :--- | :--- |
| **AI & Agents** | LangGraph, MCP (`FastMCP`), Hybrid RAG, Evals, Structured Routing, vLLM / LoRA |
| **Data & Backend** | Python, FastAPI, PostgreSQL (`pgvector`), Milvus, BigQuery, SQL |
| **Cloud & MLOps** | GCP (Vertex AI, Cloud Run, GCS), Terraform, Docker, GitHub Actions |

<details>
<summary><b>Appendix B: Archive of Course Labs, Guides & Earlier Notebooks (2024–2025)</b></summary>

- **Labs & guides:** [`multi-agent-system`](https://github.com/sabarish-ss/multi-agent-system) (course-derived Google ADK + MCP study lab: 19 demos, 7 notes) · [`custom-container-vertexai-training-guide`](https://github.com/sabarish-ss/custom-container-vertexai-training-guide)
- **LangGraph notebooks:** [`autonomous-agent`](https://github.com/sabarish-ss/autonomous-agent) · [`enterprise-search`](https://github.com/sabarish-ss/enterprise-search) · [`document-intelligence`](https://github.com/sabarish-ss/document-intelligence) · [`conversation-intelligence`](https://github.com/sabarish-ss/conversation-intelligence)
- **Risk, churn & fraud:** [`loan-default-analysis`](https://github.com/sabarish-ss/loan-default-analysis) · [`Predictive-Analysis-for-Fraudulent-Transactions`](https://github.com/sabarish-ss/Predictive-Analysis-for-Fraudulent-Transactions) · [`telecom_churn`](https://github.com/sabarish-ss/telecom_churn) · [`ola_driver_attrition_analysis`](https://github.com/sabarish-ss/ola_driver_attrition_analysis)
- **Business & exploratory:** [`ecommerce_business_analytics`](https://github.com/sabarish-ss/ecommerce_business_analytics) · [`content-based-recommender-system`](https://github.com/sabarish-ss/content-based-recommender-system) · [`LoanDataAnalytics`](https://github.com/sabarish-ss/LoanDataAnalytics) · [`NPS-Analysis-with-NumPy`](https://github.com/sabarish-ss/NPS-Analysis-with-NumPy)

</details>

---

<p align="center">
  <sub>
    Sabarish S &nbsp;·&nbsp; Bengaluru, IN &nbsp;·&nbsp; 33 public repos (<code>main</code>) &nbsp;·&nbsp;
    <a href="mailto:sabarish.analytics@gmail.com">sabarish.analytics@gmail.com</a>
  </sub>
</p>
