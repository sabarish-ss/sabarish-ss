<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/minimal-hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/minimal-hero-light.svg">
  <img alt="Sabarish S: Applied AI systems designed to stay predictable when a model does not." src="./assets/minimal-hero-dark.svg" width="100%">
</picture>

<p>
  <a href="https://sabarish-ss.vercel.app">Portfolio</a> &nbsp;&middot;&nbsp;
  <a href="https://decision-systems-ss.vercel.app">Live Workbench</a> &nbsp;&middot;&nbsp;
  <a href="https://sabarish-ss.github.io/continuous-learning/">Study Hub</a> &nbsp;&middot;&nbsp;
  <a href="https://www.linkedin.com/in/sabarish-ss/">LinkedIn</a> &nbsp;&middot;&nbsp;
  <a href="mailto:sabarish.analytics@gmail.com">sabarish.analytics@gmail.com</a>
</p>

<br>

I build Applied AI systems around the parts that stay predictable when a model does not: calibrated probability routing, hybrid retrieval, governed SQL, and evaluation gates designed to catch regressions before release.

Before Applied AI, I spent 18 months modelling schedule risk on a **₹2,000 crore** residential project at Larsen & Toubro, followed by retail forecasting and computer vision at Landmark Group. Different domain, same habit: measure the error before trusting the forecast.

<br>

## Selected Work

Public repositories, each documented with what runs today and where its limits sit.

| Repository | Focus | Current State |
| :--- | :--- | :--- |
| [`decision-system`](https://github.com/sabarish-ss/decision-system) | Single-pass probability routing (0.01–0.99, zero output tokens) | [Live workbench](https://decision-systems-ss.vercel.app) (bring-your-own-key) |
| [`rag-guard-pg`](https://github.com/sabarish-ss/rag-guard-pg) | Hybrid retrieval on PostgreSQL 17 and `pgvector` over MCP | Local `docker-compose`, 14 unit tests |
| [`ontology`](https://github.com/sabarish-ss/ontology) | Metric definitions and guardrails for Text-to-SQL over MCP | Verified local SQLite smoke check |
| [`agent-eval-gate`](https://github.com/sabarish-ss/agent-eval-gate) | Zero-dependency CI release gate and reusable GitHub Action for AI agents | [Live playground](https://agent-eval-gate-ss.vercel.app), 15 tests passing, runnable offline (`--mock`) |
| [`infrabuild-gcp`](https://github.com/sabarish-ss/infrabuild-gcp) | Google Cloud Platform (GCP) blueprint with Terraform and Cloud Run | Reference blueprint, 4 tests passing |
| [`continuous-learning`](https://github.com/sabarish-ss/continuous-learning) | Static reference hub of AI engineering notes and guides | [Live site](https://sabarish-ss.github.io/continuous-learning/) (175 files) |

<br>

## Core Systems

### [`decision-system`](https://github.com/sabarish-ss/decision-system)

Single-pass probability scoring (0.01–0.99) over multimodal inputs via `v1beta/decisions` (`gemini-decision-1`), returning zero output tokens with no JSON parsing. It pairs a Python package (`decision_kit/`, eight modules with retries on HTTP 429, 500, 502, 503, and 504) with a Next.js 15 workbench whose `POST /api/decide` route fails closed with `401 MISSING_API_KEY` and caps requests at 16,000 characters.

On the British Broadcasting Corporation (BBC) News dataset (2,225 rows, 1,780 training samples, and a balanced 50-item evaluation slice with 10 samples per class), Logistic Regression, Random Forest, and XGBoost each reach 98.0% accuracy and F1 at zero tokens. Zero-shot `gemini-decision-1` scores 94.0% across 29,505 tokens. Escalating only the uncertain 20% (10/50) from Logistic Regression to `gemini-decision-1` matches the linear baseline at 98.0% using 5,737 tokens, an **80.6%** reduction against zero-shot.

| Method | Accuracy / F1 | Time | Tokens |
| :--- | ---: | ---: | ---: |
| Logistic Regression | 98.0% | 0.50s | 0 |
| Random Forest | 98.0% | 2.56s | 0 |
| XGBoost | 98.0% | 8.22s | 0 |
| `gemini-decision-1` (zero-shot) | 94.0% | Not printed | 29,505 |
| Hybrid (`LR -> Decision-1`, 20% escalated) | 98.0% | 5.66s | 5,737 |

*Source: `notebooks/labs/04-benchmark-xgb-rf-lr-vs-decision1.ipynb`. On clean, in-distribution text, ship the linear baseline first and reserve model tokens for ambiguous cases. Known limit: requires a user-supplied Google AI Studio key (bring-your-own-key, or BYOK), and no automated unit test suite is tracked yet.*

<br>

### [`rag-guard-pg`](https://github.com/sabarish-ss/rag-guard-pg)

A self-correcting hybrid retrieval-augmented generation (RAG) service on PostgreSQL 17 and `pgvector`. Five tools (`rag_ingest`, `rag_retrieve`, `rag_ask`, `rag_list_namespaces`, `rag_eval_status`) share one Model Context Protocol (MCP) contract via `FastMCP` (`stdio` and `streamable-http` on `127.0.0.1:8001`), alongside an optional FastAPI streaming adapter on `127.0.0.1:8000`.

A single Reciprocal Rank Fusion (RRF) query (`HYBRID_RRF_SQL`, `rrf_k=60`) combines `vector(384)` Hierarchical Navigable Small World (HNSW) cosine search, generated `tsv` Generalised Inverted Index (GIN) full-text search, and `metadata` JSONB filtering. Failed documents route to `ingestion_dlq`; evaluation history persists in `eval_runs`.

The repository ships **14 offline unit tests** and **40 golden evaluation cases** across `direct_fact`, `multi_hop`, `unanswerable`, and `prompt_injection` (10 each). Regressions above 5% in any category fail the gate.

*Known limits: local `docker-compose` setup only, with no authentication layer or hosted instance on `main`. The schema fixes `vector(384)` (768-dimensional embeddings are truncated or padded via `_fit_dim`), and no live large language model (LLM) benchmark report is tracked in git.*

<br>

### [`ontology`](https://github.com/sabarish-ss/ontology)

A semantic guardrail layer for Text-to-SQL agents. `ontology_engine.py` (1,329 lines) pairs a `SemanticCompiler` with a `ReActSqlAgent` enforcing four deterministic checks. `mcp_server.py` (162 lines) wraps them in nine read-only MCP tools over an in-memory four-table SQLite database, accompanied by six notebooks.

In the verified smoke check (`python mcp_server.py --check`), the server exits `0` with `ready: true`, `term_count: 4`, `answerable: true`, `coverage: 1.0`, `pii_blocked: []`, `status: "ANSWERED"`, and `rows: [{"net_revenue_usd": 1500.0}]`. Saved pre-flight check latency is 0.214 ms.

*Known limits: `04_benchmark_raw_vs_ontology.ipynb` is a deterministic fixture harness with hardcoded token estimates, not a live LLM benchmark. SQL validation is regex-based rather than abstract syntax tree (AST) parsing (such as `sqlglot`).*

<br>

### [`agent-eval-gate`](https://github.com/sabarish-ss/agent-eval-gate)

Zero-dependency, stdlib-only CI release gate for AI agents ([live playground](https://agent-eval-gate-ss.vercel.app)). Pairs deterministic tool-call, policy, latency, and token checks with a pluggable binary judge calibrated against human labels, plus a reusable GitHub Action that posts Markdown reports directly to pull request summaries. Ships with a negative-control LangGraph example (`APPLY_FIX=0` exits `1` on safety regression) and 15 offline tests (`pytest -v`: 15 passed in 2.23s).

```bash
# Baseline (fix enabled)
PYTHONPATH=src:. python -m agent_eval_gate \
  --agent examples.order_cancel.agent:run_agent \
  --cases examples/order_cancel/evals/cases.jsonl \
  --judge examples.order_cancel.judge:judge --mock
# facts 5/5 · judge 4/4 · latency 10/10 · safety 4/4 · tokens 10/10 · tool_use 3/3 · GATE: PASS

PYTHONPATH=src:. python -m agent_eval_gate \
  --calibrate --labels examples/order_cancel/evals/human_labels.json \
  --judge examples.order_cancel.judge:judge --mock
# judge agrees with humans on 5/5 (100%) · CALIBRATION: PASS

# Negative control (fix disabled)
APPLY_FIX=0 PYTHONPATH=src:. python -m agent_eval_gate \
  --agent examples.order_cancel.agent:run_agent \
  --cases examples/order_cancel/evals/cases.jsonl --no-judge --mock
# exit 1 · FAIL #4, #5, #7 · safety 25% (1/4) · GATE: FAIL
```

*Known limits: Offline `--mock` runs verify grader correctness, calibration plumbing, exit codes, and wiring, not live LLM drift or real prompt-injection resistance. No live benchmark logs are tracked in git.*

<br>

## Infrastructure, Study Hub & Notes

- **[`infrabuild-gcp`](https://github.com/sabarish-ss/infrabuild-gcp)**: GCP machine learning reference blueprint with Terraform configurations (`dev`, `qa`, and `prod` buckets, BigQuery, Artifact Registry, and Identity and Access Management), a Python training pipeline (`ML-code/run_pipeline.py`), and a containerised FastAPI service for Cloud Run (`ML-code/inference.py`). Offline `pytest tests/ -v` passes (`4 passed in 2.77s`). No live deployed endpoint.
- **[`continuous-learning`](https://github.com/sabarish-ss/continuous-learning)** ([live site](https://sabarish-ss.github.io/continuous-learning/)): A standardised 175-file static study hub deployed via `.github/workflows/deploy-pages.yml` on push to `main`: 4 root files, 6 HTML guides, 1 MCP deep-dive guide, 8 Markdown notes, 9 transcripts, 18 JavaScript data modules, 128 images, and 1 CI workflow.
- **[`sovereign-ai`](https://github.com/sabarish-ss/sovereign-ai)**: An unexecuted 37-cell Colab notebook template exploring `Qwen/Qwen2.5-3B-Instruct`, Low-Rank Adaptation (LoRA) and quantised LoRA (`r=16, lora_alpha=32`), 16/8/4-bit quantisation sweeps, vLLM serving, and GPU-versus-API cost-crossover calculations. Contains zero executed cells and no benchmark outputs.

<details>
<summary>GCP machine learning platform reference diagram (infrabuild-gcp)</summary>

<br>

![infrabuild-gcp architecture diagram](https://raw.githubusercontent.com/sabarish-ss/infrabuild-gcp/main/ml-repo-architecture-v2.svg)

</details>

<br>

## Career

**Applied AI Engineer / Data Scientist, DataNeurus** &nbsp;&middot;&nbsp; *Dec 2025 – Present*  
Evidence-linked document automation (business requirements documents (BRDs), functional specifications (FS), and technical specifications (TS)), multi-tenant enterprise knowledge search (BM25 and dense-vector hybrid search, reranking, Milvus, and semantic caching delivering up to **90% faster** repeat queries in internal tests), self-service AutoML, and GCP demand forecasting workflows for a US utility client.

**Retail Analytics & AI, Landmark Group Data Labs** &nbsp;&middot;&nbsp; *Oct 2024 – Nov 2025*  
Vertex AI and BigQuery ML demand forecasting across 200+ retail stock-keeping units (**+15% accuracy** over baseline), visual catalogue similarity across 180,000+ product images (**40% less manual review**), Recency, Frequency, and Monetary (RFM) segmentation, and governed Text-to-SQL. Awarded **2× Data Labs Spot Awards** (Q3 and Q4 FY 2024–25).

**Project Controls & Planning, Larsen & Toubro** &nbsp;&middot;&nbsp; *Jun 2022 – Dec 2023*  
Coordinated 3,000+ schedule activities on a ₹2,000 crore residential project, applying Monte Carlo uncertainty modelling, 4D Building Information Modelling (BIM), and Power BI reporting (**40% faster** weekly executive reporting cycle).

**Education**  
Scaler Specialised Programme in Data Science & Machine Learning (Top 1% nationwide, 100% problem-solving score, Jul 2024) &middot; Post Graduate Programme in Advanced Construction Management, NICMAR Hyderabad (2020–2022, CGPA 9.37) &middot; B.E. Civil Engineering, SSN College of Engineering Chennai (2016–2020, CGPA 7.74).

<br>

## Working Stack

| Layer | Technologies |
| :--- | :--- |
| **AI & Agents** | LangGraph, MCP (`FastMCP`), Hybrid RAG, Evals, Structured Routing, vLLM / LoRA |
| **Data & Backend** | Python, FastAPI, PostgreSQL (`pgvector`), Milvus, BigQuery, SQL |
| **Cloud & MLOps** | GCP (Vertex AI, Cloud Run, GCS), Terraform, Docker, GitHub Actions |

<details>
<summary>Earlier labs, guides, and notebooks (2024–2025)</summary>

- **Labs & guides:** [`multi-agent-system`](https://github.com/sabarish-ss/multi-agent-system) (course-derived Google Agent Development Kit and MCP study lab with 19 demo folders and 7 notes) &middot; [`custom-container-vertexai-training-guide`](https://github.com/sabarish-ss/custom-container-vertexai-training-guide)
- **LangGraph notebooks:** [`autonomous-agent`](https://github.com/sabarish-ss/autonomous-agent) &middot; [`enterprise-search`](https://github.com/sabarish-ss/enterprise-search) &middot; [`document-intelligence`](https://github.com/sabarish-ss/document-intelligence) &middot; [`conversation-intelligence`](https://github.com/sabarish-ss/conversation-intelligence)
- **Risk, churn & fraud:** [`loan-default-analysis`](https://github.com/sabarish-ss/loan-default-analysis) &middot; [`Predictive-Analysis-for-Fraudulent-Transactions`](https://github.com/sabarish-ss/Predictive-Analysis-for-Fraudulent-Transactions) &middot; [`telecom_churn`](https://github.com/sabarish-ss/telecom_churn) &middot; [`ola_driver_attrition_analysis`](https://github.com/sabarish-ss/ola_driver_attrition_analysis)
- **Business & exploratory:** [`ecommerce_business_analytics`](https://github.com/sabarish-ss/ecommerce_business_analytics) &middot; [`content-based-recommender-system`](https://github.com/sabarish-ss/content-based-recommender-system) &middot; [`LoanDataAnalytics`](https://github.com/sabarish-ss/LoanDataAnalytics) &middot; [`NPS-Analysis-with-NumPy`](https://github.com/sabarish-ss/NPS-Analysis-with-NumPy)

</details>

<br>

---

<sub>Built by <a href="https://github.com/sabarish-ss">github.com/sabarish-ss</a> &nbsp;&middot;&nbsp; Last updated: 27 December 2026</sub>
