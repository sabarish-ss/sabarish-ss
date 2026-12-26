# Sabarish S

Applied AI engineer building reliable LLM systems: probability routing, hybrid retrieval, and CI release gates.

Before retail ML and enterprise AI, I spent 18 months modeling schedule risk on a ₹2,000 crore construction project (L&T). Same discipline, different stack: systems that fail loudly instead of guessing.

Bengaluru · [Portfolio](https://sabarish-ss.github.io) · [Decision Systems](https://decision-systems-ss.vercel.app) · [Study Hub](https://sabarish-ss.github.io/continuous-learning/) · [LinkedIn](https://www.linkedin.com/in/sabarish-ss/) · [Email](mailto:sabarish.analytics@gmail.com)

> **Verified impact:** **+15%** forecast accuracy (200+ retail SKUs) · **180K+** product images embedded (**40%** less manual review) · **up to 90%** faster repeat search queries *(internal tests)* · **2×** Data Labs Spot Awards · **Top 1%** Scaler DS & ML

---

## Proof Index

| Project | Failure mode → Fix | Status | Start here |
|---|---|---|---|
| **[decision-system](https://github.com/sabarish-ss/decision-system)** | Brittle JSON routing → single-pass `0.01-0.99` score | `live · BYOK` | [Try app](https://decision-systems-ss.vercel.app) |
| **[rag-guard-pg](https://github.com/sabarish-ss/rag-guard-pg)** | Duplicated RAG logic → one MCP contract on `pgvector` | `docker · local` | [SQL schema](https://github.com/sabarish-ss/rag-guard-pg/blob/main/sql/schema.sql) |
| **[llm-evals-order-cancel-agent](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)** | Silent agent regressions → CI release gate (`10/10` mock) | `runnable · mock` | [CI gate](https://github.com/sabarish-ss/llm-evals-order-cancel-agent/blob/main/.github/workflows/evals.yml) |
| **[InfraBuild-GCP](https://github.com/sabarish-ss/InfraBuild-GCP)** | Coupled ML scripts → Terraform + training + Cloud Run API | `blueprint · main` | [Arch SVG](https://github.com/sabarish-ss/InfraBuild-GCP/blob/main/ml-repo-architecture-v2.svg) |
| **[ontology](https://github.com/sabarish-ss/ontology)** | Raw SQL hallucinations → semantic layer + 9 MCP tools | `verified · sqlite` | [MCP server](https://github.com/sabarish-ss/ontology/blob/main/mcp_server.py) |
| **[continuous-learning](https://github.com/sabarish-ss/continuous-learning)** | Scattered notes → 175-file AI engineering study hub | `live · pages` | [Open hub](https://sabarish-ss.github.io/continuous-learning/) |

```text
Input -> decision-system (0.01-0.99 score, 0 out tokens)
              |
              +-> rag-guard-pg (FastMCP, single-SQL hybrid RRF)
              +-> ontology     (semantic layer, 9 read-only MCP tools)
              v
         llm-evals-order-cancel-agent (CI gate -> PASS/BLOCK)
```
*Independent repos; not a single deployed stack.*

---

## Three failure modes I got tired of debugging

### 1. Brittle JSON classification → [decision-system](https://github.com/sabarish-ss/decision-system) · [live demo](https://decision-systems-ss.vercel.app)

Single forward pass over multimodal inputs via `gemini-decision-1`: returns a `0.01-0.99` probability with `0` output tokens and no JSON parsing. Ships a Python client (`decision_kit/` with retry/backoff) and a Next.js 15 workbench (fails closed with `401 MISSING_API_KEY`).

Executed BBC News benchmark (`04-benchmark-xgb-rf-lr-vs-decision1.ipynb`, 50-item balanced slice):
- `LR` (`0.50s`) / `RF` (`2.56s`) / `XGB` (`8.22s`): **`98.0%`** Acc/F1 (`0` tokens)
- `gemini-decision-1` zero-shot: **`94.0%`** (`29,505` tokens)
- Hybrid (`LR -> Decision-1` on `10/50` = `20%`): **`98.0%`**, `5.66s`, `5,737` tokens (**`-80.6%`** tokens)

`Scope: BYOK (Google AI Studio key in browser); no automated unit test suite tracked yet.`

### 2. Silent retrieval drift across clients → [rag-guard-pg](https://github.com/sabarish-ss/rag-guard-pg)

Single-SQL hybrid RRF (`HYBRID_RRF_SQL`, `rrf_k=60`) combining `vector(384)` HNSW cosine and generated `tsvector` GIN on Postgres 17 + `pgvector`, with `ingestion_dlq` and `eval_runs` tables. Exposed via `FastMCP` (`stdio` + `streamable-http`, 5 tools) and an optional FastAPI SSE adapter.

**14 offline unit tests** · **40 golden eval cases** (10 each: `direct_fact`, `multi_hop`, `unanswerable`, `prompt_injection`) with per-category regression gating.

`Scope: local docker-compose.yml; no auth, no hosted demo, no live LLM benchmark report in git.`

### 3. Prompt regressions reaching prod → [llm-evals-order-cancel-agent](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)

CI/CD eval harness and strict 100% release gate for a LangGraph/LangChain customer-support agent (`.github/workflows/evals.yml`).

```bash
PYTHONPATH=src python -m order_cancel_agent.run_evals --mock
# -> 10/10 PASS · GATE: PASS  (judge calibration: 5/5)

APPLY_FIX=0 PYTHONPATH=src python -m order_cancel_agent.run_evals --mock --no-judge
# -> exit 1 · FAIL #4, #5, #7 · safety 25% (1/4) · GATE: FAIL
```
*Tests: `pytest -v` -> `5 passed`. PowerShell: `$env:PYTHONPATH="src"; python -m order_cancel_agent.run_evals --mock`.*

`Mock boundary: --mock checks harness, grader, calibration, and wiring regressions, not live LLM drift or real prompt-injection resistance.`

---

## Infra, semantics & labs

- **[InfraBuild-GCP](https://github.com/sabarish-ss/InfraBuild-GCP)** (`main`): GCP ML blueprint separating Terraform (`dev`/`qa`/`prod` GCS, BigQuery, Artifact Registry, IAM), training pipeline (`ML-code/run_pipeline.py`), and Dockerized FastAPI Cloud Run API. Start with `GUIDE/`. `pytest: 4 passed offline · no live endpoint.`
- **[ontology](https://github.com/sabarish-ss/ontology)**: `SemanticCompiler` + `ReActSqlAgent` (4 deterministic guardrails) and `mcp_server.py` (9 read-only `FastMCP` tools over in-memory SQLite). `--check -> net_revenue_usd: 1500.0 (0.214 ms saved pre-flight)`. `Scope: benchmark notebook is a fixture harness, not a live LLM eval; regex SQL validation.`
- **[continuous-learning](https://github.com/sabarish-ss/continuous-learning)** · [live site](https://sabarish-ss.github.io/continuous-learning/): 175 tracked files (6 HTML guides, 1 deep-dive, 8 Markdown notes, 9 transcripts, 18 JS data modules, 128 images), auto-deployed to GitHub Pages on push to `main`.
- **[sovereign-ai](https://github.com/sabarish-ss/sovereign-ai)**: Unexecuted 37-cell Colab template: `Qwen/Qwen2.5-3B-Instruct`, LoRA/QLoRA (`r=16, lora_alpha=32`), 16/8/4-bit quantization sweep, vLLM serving, and GPU-vs-API cost-crossover math. `No benchmark outputs yet.`

<details>
<summary><b>View GCP ML architecture diagram (InfraBuild-GCP · main blueprint)</b></summary>

<br>

![InfraBuild-GCP ML Platform Architecture](https://raw.githubusercontent.com/sabarish-ss/InfraBuild-GCP/main/ml-repo-architecture-v2.svg)

</details>

---

## Engineering rules

- **Run classical ML first on structured text.** On BBC News, Logistic Regression matched `98.0%` at `0` tokens; cascading to a decision model only on `20%` of items cut tokens by `80.6%`.
- **Put retrieval and metric definitions behind one contract.** Copy-pasted prompt instructions drift across clients; one MCP server or semantic layer keeps them aligned.
- **Gate wiring bugs before tuning LLM judges.** Offline deterministic checks catch broken tool contracts and safety flags in under a second.

---

## Trajectory

- **Dec 2025 – Present · Applied AI Engineer / Data Scientist, DataNeurus:** Evidence-linked document automation (BRDs/FS/TS), multi-tenant enterprise search (BM25 + dense vectors, reranking, Milvus, semantic cache up to 90% faster on repeat queries in internal tests), self-service AutoML, and GCP demand forecasting for a U.S. utility client.
- **Oct 2024 – Nov 2025 · Retail Analytics & AI, Landmark Group Data Labs:** Vertex AI / BigQuery ML demand forecasting across 200+ retail SKUs (+15% accuracy over baseline), image-embedding catalog similarity across 180K+ product images (40% less manual review), RFM segmentation, and governed Text-to-SQL. *2× Data Labs Spot Awards (Q3 & Q4 FY 2024–25).*
- **Jun 2022 – Dec 2023 · Project Controls & Planning, Larsen & Toubro:** Coordinated 3,000+ schedule activities on a ₹2,000 crore residential project using Monte Carlo uncertainty modeling, 4D BIM, and Power BI reporting (40% faster weekly executive reporting cycle).

*Credentials: Scaler Specialized Program in DS & ML (Top 1% nationwide, 100% problem-solving score, Jul 2024) · PGP, Advanced Construction Management, NICMAR Hyderabad (2022, CGPA 9.37) · B.E., Civil Engineering, SSN College of Engineering Chennai (2020, CGPA 7.74).*

---

<details>
<summary><b>Course labs, guides & older notebooks (2024–2025)</b></summary>

**Labs & guides**
- [multi-agent-system](https://github.com/sabarish-ss/multi-agent-system): Course-derived Google ADK and MCP study lab (19 demos, 7 companion notes).
- [custom-container-vertexai-training-guide](https://github.com/sabarish-ss/custom-container-vertexai-training-guide): HTML reference guide with images for custom-container Vertex AI training.

**Single-notebook LangGraph labs**
- [autonomous-agent](https://github.com/sabarish-ss/autonomous-agent): Policy guardrails, HITL interrupts, and tau-bench-style `pass@k`.
- [enterprise-search](https://github.com/sabarish-ss/enterprise-search): Grounded RAG with citations and MRR/Recall.
- [document-intelligence](https://github.com/sabarish-ss/document-intelligence): Contract JSON extraction with field P/R.
- [conversation-intelligence](https://github.com/sabarish-ss/conversation-intelligence): Diarized audio to structured JSON.

**Earlier DS & analytics notebooks (2024–2025)**
- *Risk, churn & fraud:* [loan-default-analysis](https://github.com/sabarish-ss/loan-default-analysis), [Predictive-Analysis-for-Fraudulent-Transactions](https://github.com/sabarish-ss/Predictive-Analysis-for-Fraudulent-Transactions), [telecom_churn](https://github.com/sabarish-ss/telecom_churn), [ola_driver_attrition_analysis](https://github.com/sabarish-ss/ola_driver_attrition_analysis).
- *Business, recommenders & exploratory:* [ecommerce_business_analytics](https://github.com/sabarish-ss/ecommerce_business_analytics), [content-based-recommender-system](https://github.com/sabarish-ss/content-based-recommender-system), [LoanDataAnalytics](https://github.com/sabarish-ss/LoanDataAnalytics), [NPS-Analysis-with-NumPy](https://github.com/sabarish-ss/NPS-Analysis-with-NumPy).

</details>

---

**Contact:** [sabarish.analytics@gmail.com](mailto:sabarish.analytics@gmail.com) · [LinkedIn](https://www.linkedin.com/in/sabarish-ss/) · [Portfolio](https://sabarish-ss.github.io)
