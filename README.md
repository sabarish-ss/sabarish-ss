<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg">
    <img alt="Sabarish S — Applied AI Engineer" src="./assets/hero-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://sabarish-ss.github.io"><img src="https://img.shields.io/badge/Portfolio-0f172a?style=for-the-badge&logo=googlechrome&logoColor=38bdf8" alt="Portfolio"></a>
  <a href="https://decision-systems-ss.vercel.app"><img src="https://img.shields.io/badge/Live_Demo-0284c7?style=for-the-badge&logo=vercel&logoColor=white" alt="Decision Systems Live Demo"></a>
  <a href="https://sabarish-ss.github.io/continuous-learning/"><img src="https://img.shields.io/badge/Study_Hub-7c3aed?style=for-the-badge&logo=bookstack&logoColor=white" alt="Continuous Learning Hub"></a>
  <a href="https://www.linkedin.com/in/sabarish-ss/"><img src="https://img.shields.io/badge/LinkedIn-0f172a?style=for-the-badge&logo=linkedin&logoColor=38bdf8" alt="LinkedIn"></a>
  <a href="mailto:sabarish.analytics@gmail.com"><img src="https://img.shields.io/badge/Email-0f172a?style=for-the-badge&logo=gmail&logoColor=f8fafc" alt="Email"></a>
</p>

---

### Hey, I'm Sabarish

Most LLM demos look great until question five. I build the layer that keeps them honest when they hit real data, real latency budgets, and real users: **probability routing instead of brittle JSON**, **hybrid retrieval behind a single MCP contract**, and **CI gates that fail loudly before a prompt regression ships**.

Before AI, I spent 18 months modeling schedule uncertainty on a **₹2,000 crore** construction project at Larsen & Toubro, then shipped retail forecasting and computer vision at Landmark Group. Different domain, exact same reflex: never let a confident guess pass without a check behind it.

### Highlights

- **[decision-system](https://decision-systems-ss.vercel.app):** Live Next.js 15 workbench for single-pass `0.01-0.99` probability scoring via `gemini-decision-1` (`0` output tokens, no JSON parsing). On a 50-item BBC News slice, cascading `LR -> Decision-1` on just `20%` of items kept **`98.0%` accuracy** while cutting tokens by **`80.6%`**.
- **[rag-guard-pg](https://github.com/sabarish-ss/rag-guard-pg):** Single-SQL hybrid RRF retrieval (`vector(384)` HNSW + generated `tsvector` GIN) inside Postgres 17 + `pgvector`, exposed through `FastMCP` (`5` tools, `14` offline tests, `40` golden eval cases).
- **[llm-evals-order-cancel-agent](https://github.com/sabarish-ss/llm-evals-order-cancel-agent):** Deterministic CI release gate for a LangGraph support agent. `--mock` runs **`10/10 PASS`** in under a minute with zero API keys; flipping `APPLY_FIX=0` catches safety regressions (`25%`, `exit 1`).
- **Retail & Enterprise Scale:** **`+15%`** forecast accuracy across `200+` SKUs, **`40%`** less manual review across `180K+` product images, and semantic search caching up to **`90%`** faster on repeat queries *(internal tests)*.
- **Recognition:** **2× Data Labs Spot Awards** (Landmark Group, FY 2024-25) · **Top 1%** nationwide in Scaler DS & ML (`100%` problem-solving score, Jul 2024).

---

### How the pieces fit

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/pipeline-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/pipeline-light.svg">
    <img alt="LLM Reliability Pipeline" src="./assets/pipeline-dark.svg" width="100%">
  </picture>
</p>

| Project | Failure mode → Fix | Status | Deep dive |
| :--- | :--- | :--- | :--- |
| **[decision-system](https://github.com/sabarish-ss/decision-system)** | Brittle JSON routing → `0.01-0.99` score (`0` out tokens) | `live · BYOK` | [Try app](https://decision-systems-ss.vercel.app) |
| **[rag-guard-pg](https://github.com/sabarish-ss/rag-guard-pg)** | Duplicated RAG glue → one `FastMCP` contract on `pgvector` | `docker · local` | [SQL schema](https://github.com/sabarish-ss/rag-guard-pg/blob/main/sql/schema.sql) |
| **[llm-evals-order-cancel-agent](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)** | Silent regressions → strict CI gate (`10/10` mock) | `runnable · mock` | [CI workflow](https://github.com/sabarish-ss/llm-evals-order-cancel-agent/blob/main/.github/workflows/evals.yml) |
| **[InfraBuild-GCP](https://github.com/sabarish-ss/InfraBuild-GCP)** | Coupled ML scripts → Terraform + training + Cloud Run | `blueprint · main` | [Arch SVG](https://github.com/sabarish-ss/InfraBuild-GCP/blob/main/ml-repo-architecture-v2.svg) |
| **[ontology](https://github.com/sabarish-ss/ontology)** | Raw SQL hallucinations → semantic layer + `9` MCP tools | `verified · sqlite` | [MCP server](https://github.com/sabarish-ss/ontology/blob/main/mcp_server.py) |
| **[continuous-learning](https://github.com/sabarish-ss/continuous-learning)** | Scattered notes → 175-file interactive study hub | `live · pages` | [Open hub](https://sabarish-ss.github.io/continuous-learning/) |

---

### Three failure modes I engineered out

#### 01 · Brittle JSON classification → [decision-system](https://github.com/sabarish-ss/decision-system)
Single forward pass over multimodal inputs returning calibrated probabilities (`0.01-0.99`) with zero output tokens. Ships `decision_kit/` (Python client with retry/backoff) and the Next.js 15 workbench (`POST /api/decide` fails closed with `401 MISSING_API_KEY`).

```text
BBC News (50-item balanced slice, 04-benchmark-xgb-rf-lr-vs-decision1.ipynb)
  LR (0.50s) / RF (2.56s) / XGB (8.22s)  ->  98.0% Acc/F1  (0 tokens)
  gemini-decision-1 zero-shot            ->  94.0% Acc/F1  (29,505 tokens)
  Hybrid (LR -> Decision-1 on 10/50)     ->  98.0% Acc/F1  (5,737 tokens · -80.6%)
```
`Scope: BYOK Google AI Studio key in browser; no automated unit test suite tracked yet.`

#### 02 · Silent retrieval drift → [rag-guard-pg](https://github.com/sabarish-ss/rag-guard-pg)
One Postgres 17 + `pgvector` instance doing `HYBRID_RRF_SQL` (`rrf_k=60`, `vector(384)` HNSW + generated `tsvector` GIN) with `ingestion_dlq` and `eval_runs` tables. Served over `FastMCP` (`stdio` + `streamable-http`, 5 tools) plus optional FastAPI SSE. **14 offline unit tests** and **40 golden eval cases** (`direct_fact`, `multi_hop`, `unanswerable`, `prompt_injection`).

`Scope: local docker-compose.yml; no auth, no hosted demo, no live LLM benchmark report in git.`

#### 03 · Prompt regressions hitting prod → [llm-evals-order-cancel-agent](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)
Strict 100% release gate for a LangGraph/LangChain support agent. Run it right now with zero API keys:

```bash
PYTHONPATH=src python -m order_cancel_agent.run_evals --mock
# -> 10/10 PASS · GATE: PASS  (judge calibration: 5/5)

APPLY_FIX=0 PYTHONPATH=src python -m order_cancel_agent.run_evals --mock --no-judge
# -> exit 1 · FAIL #4, #5, #7 · safety 25% (1/4) · GATE: FAIL
```
`Tests: pytest -v -> 5 passed · Mock boundary: catches harness/wiring bugs, not live LLM drift.`

---

### Infra, semantics & labs

- **[InfraBuild-GCP](https://github.com/sabarish-ss/InfraBuild-GCP)** (`main`): Terraform (`dev`/`qa`/`prod` GCS, BigQuery, Artifact Registry, IAM) + Python training pipeline (`ML-code/run_pipeline.py`) + Dockerized FastAPI Cloud Run API. `pytest: 4 passed offline · reference blueprint, no live endpoint.`
- **[ontology](https://github.com/sabarish-ss/ontology)**: `SemanticCompiler` + `ReActSqlAgent` (4 deterministic SQL guardrails) + 9 read-only `FastMCP` tools over SQLite. `--check -> net_revenue_usd: 1500.0 (0.214 ms saved pre-flight)`. `Benchmark notebook is a fixture harness, not a live LLM eval.`
- **[continuous-learning](https://github.com/sabarish-ss/continuous-learning)** · [live site](https://sabarish-ss.github.io/continuous-learning/): 175 tracked files (6 HTML guides, 1 deep-dive, 8 notes, 9 transcripts, 18 JS data modules, 128 images), auto-deployed to GitHub Pages.
- **[sovereign-ai](https://github.com/sabarish-ss/sovereign-ai)**: Unexecuted 37-cell Colab template covering `Qwen/Qwen2.5-3B-Instruct`, LoRA/QLoRA (`r=16, lora_alpha=32`), 16/8/4-bit quantization sweep, vLLM serving, and GPU-vs-API crossover math.

<details>
<summary><b>View GCP ML platform architecture (InfraBuild-GCP · main)</b></summary>

<br>

![InfraBuild-GCP ML Platform Architecture](https://raw.githubusercontent.com/sabarish-ss/InfraBuild-GCP/main/ml-repo-architecture-v2.svg)

</details>

---

### Experience

**Applied AI Engineer / Data Scientist · DataNeurus** *(Dec 2025 – Present)*
- Building evidence-linked document automation (BRDs/FS/TS), multi-tenant enterprise search (BM25 + dense vectors, reranking, Milvus, semantic cache up to **90%** faster on repeat queries in internal tests), self-service AutoML, and GCP demand forecasting for a U.S. utility client.

**Retail Analytics & AI · Landmark Group Data Labs** *(Oct 2024 – Nov 2025)*
- Vertex AI / BigQuery ML demand forecasting across `200+` SKUs (**+15%** accuracy vs baseline), image-embedding catalog similarity across `180K+` images (**40%** less manual review), RFM segmentation, and governed Text-to-SQL. *2× Data Labs Spot Awards.*

**Project Controls & Planning · Larsen & Toubro** *(Jun 2022 – Dec 2023)*
- Coordinated `3,000+` schedule activities on a ₹2,000 crore residential project using Monte Carlo uncertainty modeling, 4D BIM, and Power BI (**40%** faster weekly executive reporting cycle).

**Credentials:** Scaler DS & ML (Top 1%, 100% problem-solving score, Jul 2024) · PGP Advanced Construction Management, NICMAR Hyderabad (2022, CGPA 9.37) · B.E. Civil Engineering, SSN College of Engineering Chennai (2020, CGPA 7.74).

---

### Stack & Rules of Thumb

| Layer | Tools |
| :--- | :--- |
| **AI & Agents** | LangGraph, MCP (`FastMCP`), Hybrid RAG, Evals, Structured Routing, vLLM / LoRA |
| **Data & Backend** | Python, FastAPI, PostgreSQL (`pgvector`), Milvus, BigQuery, SQL |
| **Cloud & MLOps** | GCP (Vertex AI, Cloud Run, GCS), Terraform, Docker, GitHub Actions |

- **Run classical ML first on structured text.** Escalate only low-confidence slices to an LLM decision model.
- **Put retrieval and metric definitions behind one contract.** Shared MCP servers and semantic layers beat copy-pasted prompt instructions.
- **Gate wiring bugs before tuning LLM judges.** Deterministic offline checks catch broken tool contracts and safety flags in under a second.

<details>
<summary><b>Course labs, guides & older notebooks (2024-2025)</b></summary>

- **Labs & guides:** [multi-agent-system](https://github.com/sabarish-ss/multi-agent-system) (course-derived Google ADK + MCP study lab: 19 demos, 7 notes) · [custom-container-vertexai-training-guide](https://github.com/sabarish-ss/custom-container-vertexai-training-guide)
- **LangGraph notebooks:** [autonomous-agent](https://github.com/sabarish-ss/autonomous-agent) · [enterprise-search](https://github.com/sabarish-ss/enterprise-search) · [document-intelligence](https://github.com/sabarish-ss/document-intelligence) · [conversation-intelligence](https://github.com/sabarish-ss/conversation-intelligence)
- **Risk, churn & fraud:** [loan-default-analysis](https://github.com/sabarish-ss/loan-default-analysis) · [Predictive-Analysis-for-Fraudulent-Transactions](https://github.com/sabarish-ss/Predictive-Analysis-for-Fraudulent-Transactions) · [telecom_churn](https://github.com/sabarish-ss/telecom_churn) · [ola_driver_attrition_analysis](https://github.com/sabarish-ss/ola_driver_attrition_analysis)
- **Business & exploratory:** [ecommerce_business_analytics](https://github.com/sabarish-ss/ecommerce_business_analytics) · [content-based-recommender-system](https://github.com/sabarish-ss/content-based-recommender-system) · [LoanDataAnalytics](https://github.com/sabarish-ss/LoanDataAnalytics) · [NPS-Analysis-with-NumPy](https://github.com/sabarish-ss/NPS-Analysis-with-NumPy)

</details>

---

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sabarish-ss/sabarish-ss/snake/github-contribution-grid-snake-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/sabarish-ss/sabarish-ss/snake/github-contribution-grid-snake.svg">
    <img alt="Contribution snake" src="https://raw.githubusercontent.com/sabarish-ss/sabarish-ss/snake/github-contribution-grid-snake-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <sub>Building something where confident guesses are expensive? <a href="mailto:sabarish.analytics@gmail.com">sabarish.analytics@gmail.com</a> · <a href="https://www.linkedin.com/in/sabarish-ss/">LinkedIn</a> · <a href="https://sabarish-ss.github.io">Portfolio</a></sub>
</p>
