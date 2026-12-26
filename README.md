# Sabarish S

Applied AI engineer working on the parts that keep LLM apps reliable: probability routing, hybrid retrieval, and release-gating evals.

Before moving into retail ML and enterprise AI, I spent 18 months quantifying schedule risk on a ₹2,000 crore construction project. In both worlds, confident guesses break things. My public code puts probabilities, citations, and CI gates where guesswork usually sits.

Bengaluru · [Portfolio](https://sabarish-ss.github.io) · [Decision Systems](https://decision-systems-ss.vercel.app) · [Study Hub](https://sabarish-ss.github.io/continuous-learning/) · [LinkedIn](https://www.linkedin.com/in/sabarish-ss/) · [Email](mailto:sabarish.analytics@gmail.com)

> **Verified impact:** **+15%** forecast accuracy (200+ retail SKUs) · **180K+** product images embedded (**40%** less manual review) · **up to 90%** faster repeat search queries *(internal tests)* · **2×** Data Labs Spot Awards · **Top 1%** Scaler DS & ML

---

## Proof Index

| Project | Failure mode → Fix | Status | Start here |
|---|---|---|---|
| **[decision-system](https://github.com/sabarish-ss/decision-system)** | Brittle JSON routing → single-pass `0.01-0.99` score | `live · BYOK` | [Try app](https://decision-systems-ss.vercel.app) |
| **[rag-guard-pg](https://github.com/sabarish-ss/rag-guard-pg)** | Duplicated RAG logic → one MCP contract on `pgvector` | `docker · local` | [Read contract](https://github.com/sabarish-ss/rag-guard-pg) |
| **[llm-evals-order-cancel-agent](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)** | Silent agent regressions → CI release gate (`5/5` pytest) | `runnable · mock` | [Gate spec](https://github.com/sabarish-ss/llm-evals-order-cancel-agent) |
| **[InfraBuild-GCP](https://github.com/sabarish-ss/InfraBuild-GCP)** | Coupled ML scripts → Terraform + training + Cloud Run API | `blueprint · main` | [Arch SVG](https://github.com/sabarish-ss/InfraBuild-GCP/blob/main/ml-repo-architecture-v2.svg) |
| **[ontology](https://github.com/sabarish-ss/ontology)** | Raw SQL hallucinations → semantic layer + 9 MCP tools | `verified · sqlite` | [Smoke check](https://github.com/sabarish-ss/ontology) |
| **[continuous-learning](https://github.com/sabarish-ss/continuous-learning)** | Forgotten notes → 175-file AI engineering study hub | `live · pages` | [Open hub](https://sabarish-ss.github.io/continuous-learning/) |

**Where to start:** Agents & routing → `decision-system`, `llm-evals-order-cancel-agent` · RAG & MCP → `rag-guard-pg`, `ontology/mcp_server.py` · GCP & cost → `InfraBuild-GCP` (`main`), `sovereign-ai`

```text
Input -> decision-system (0.01-0.99 score, 0 out tokens)
              |
              +-> rag-guard-pg (FastMCP, single-SQL hybrid RRF)
              +-> ontology     (semantic layer, 9 read-only MCP tools)
              v
         llm-evals-order-cancel-agent (CI gate -> PASS/BLOCK)
```
*Four independent repos covering the four joints where LLM apps fail.*

---

## Three failure modes I got tired of debugging

### 1. Brittle JSON classification → [decision-system](https://github.com/sabarish-ss/decision-system) · [live demo](https://decision-systems-ss.vercel.app)

Uses `gemini-decision-1` for a single forward pass over multimodal inputs, returning a probability between `0.01` and `0.99` with `0` output tokens and no JSON parsing. Includes Python `decision_kit/` (`ask_many`, retries on `429/500/502/503/504`) and the Next.js 15 workbench behind the live demo (fails closed with `401 MISSING_API_KEY`).

On the executed BBC News 50-item balanced eval slice (`04-benchmark-xgb-rf-lr-vs-decision1.ipynb`): `LR`/`RF`/`XGB` each hit `98.0%` Acc/F1 (`0` tokens), zero-shot `gemini-decision-1` hit `94.0%` (`29,505` tokens), and a hybrid cascade (`LR -> Decision-1` on `20%` of items) hit `98.0%` in `5.66s` using `5,737` tokens (**`-80.6%`** tokens).

`Scope: live app uses BYOK (Google AI Studio key in browser); no automated unit test suite tracked yet.`

### 2. Silent retrieval drift across clients → [rag-guard-pg](https://github.com/sabarish-ss/rag-guard-pg)

MCP-first (`FastMCP`, `stdio` + `streamable-http` with 5 tools) self-correcting Hybrid RAG on PostgreSQL 17 + `pgvector`, with an optional FastAPI SSE adapter. Combines `vector(384)` HNSW cosine and generated `tsvector` GIN search inside one SQL query (`HYBRID_RRF_SQL`, `rrf_k=60`), plus `ingestion_dlq` and `eval_runs` tables.

Verified offline inventory: **14 offline unit tests** and **40 golden eval cases** (10 each: `direct_fact`, `multi_hop`, `unanswerable`, `prompt_injection`) with per-category regression gating.

`Scope: local docker-compose.yml setup; no auth layer, hosted instance, or live LLM benchmark report in git.`

### 3. Prompt regressions reaching prod → [llm-evals-order-cancel-agent](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)

CI/CD eval and release-gating harness for a LangGraph/LangChain customer-support agent (`.github/workflows/evals.yml`, strict 100% pass-rate gate).

```bash
PYTHONPATH=src python -m order_cancel_agent.run_evals --mock
# -> 10/10 PASS · GATE: PASS  (judge calibration: 5/5)

APPLY_FIX=0 PYTHONPATH=src python -m order_cancel_agent.run_evals --mock --no-judge
# -> exit 1 · FAIL #4, #5, #7 · safety 25% (1/4) · GATE: FAIL
```
*Offline tests: `pytest -v` -> `5 passed`. PowerShell: `$env:PYTHONPATH="src"; python -m order_cancel_agent.run_evals --mock`.*

`Mock boundary: --mock catches harness, grader, calibration, and wiring regressions, not live LLM drift.`

---

## Infrastructure, semantics & public craft

- **[InfraBuild-GCP](https://github.com/sabarish-ss/InfraBuild-GCP)** (`main` branch): Separates infra, training, and serving on GCP. Terraform provisions `dev`/`qa`/`prod` environments (GCS buckets, BigQuery, Artifact Registry, IAM); Python runs data → BigQuery → GCS → feature engineering → training → GCS model artifact; serving is a Dockerized FastAPI API for Cloud Run. Start with `GUIDE/`. `Verified: pytest 4 passed offline · reference blueprint on main, no live endpoint.`
- **[ontology](https://github.com/sabarish-ss/ontology)**: Semantic compiler + `ReActSqlAgent` with 4 deterministic SQL guardrails and `mcp_server.py` (`FastMCP`, 9 read-only tools over an in-memory SQLite DB). `Verified: python mcp_server.py --check -> net_revenue_usd: 1500.0 (0.214 ms saved pre-flight latency).` `Scope: 04_benchmark_raw_vs_ontology.ipynb is a deterministic fixture harness, not a live LLM eval; SQL validation is regex-based.`
- **[continuous-learning](https://github.com/sabarish-ss/continuous-learning)** · [live site](https://sabarish-ss.github.io/continuous-learning/): 175 tracked files (6 HTML guides, 1 deep-dive, 8 Markdown notes, 9 transcripts, 18 JS data modules, 128 images), auto-deployed to GitHub Pages on push to `main`.
- **[sovereign-ai](https://github.com/sabarish-ss/sovereign-ai)**: Unexecuted 37-cell Colab notebook lab template covering `Qwen/Qwen2.5-3B-Instruct`, LoRA/QLoRA (`r=16, lora_alpha=32`), 16/8/4-bit quantization sweep, vLLM serving, and cost-crossover math (`gpu_month_usd` vs API cost). `Scope: 0 executed cells, no benchmark outputs recorded yet.`

<details>
<summary><b>View GCP ML architecture diagram (InfraBuild-GCP · main blueprint)</b></summary>

<br>

![InfraBuild-GCP ML Platform Architecture](https://raw.githubusercontent.com/sabarish-ss/InfraBuild-GCP/main/ml-repo-architecture-v2.svg)

</details>

---

## Rules of thumb

- **Return scores, not prose, when you only need a decision.** Read a probability directly instead of parsing JSON (`decision-system`).
- **Make retrieval and semantics contracts, not prompt text.** One MCP tool or semantic layer beats duplicated glue code (`rag-guard-pg`, `ontology`).
- **Run cheap deterministic gates before debating live judges.** Catch wiring bugs offline in seconds, and do crossover math before defaulting to APIs or self-hosting (`llm-evals-order-cancel-agent`, `sovereign-ai`).

---

## Trajectory

- **Dec 2025 to present · Applied AI Engineer / Data Scientist, DataNeurus:** Evidence-linked document automation (BRDs/FS/TS), multi-tenant enterprise search (BM25 + dense vectors, reranking, Milvus, semantic cache up to 90% faster on repeat queries in internal tests), self-service AutoML, and GCP demand forecasting for a U.S. utility client.
- **Oct 2024 to Nov 2025 · Retail Analytics & AI, Landmark Group Data Labs:** Vertex AI / BigQuery ML demand forecasting across 200+ retail SKUs (+15% accuracy over baseline), image-embedding catalog similarity across 180K+ product images (40% less manual review), RFM segmentation, and governed Text-to-SQL. *2× Data Labs Spot Awards (Q3 & Q4 FY 2024-25).*
- **Jun 2022 to Dec 2023 · Project Controls & Planning, Larsen & Toubro:** Coordinated 3,000+ schedule activities on a ₹2,000 crore residential project using Monte Carlo uncertainty modeling, 4D BIM, and Power BI reporting (40% faster weekly executive reporting cycle).

*Credentials: Scaler Specialized Program in DS & ML (Top 1% nationwide, 100% problem-solving score, Jul 2024) · PGP, Advanced Construction Management, NICMAR Hyderabad (2022, CGPA 9.37) · B.E., Civil Engineering, SSN College of Engineering Chennai (2020, CGPA 7.74).*

---

<details>
<summary><b>Course labs, guides & older notebooks (2024-2025)</b></summary>

**Labs & guides**
- [multi-agent-system](https://github.com/sabarish-ss/multi-agent-system): Course-derived Google ADK and MCP study lab (19 demos, 7 companion notes).
- [custom-container-vertexai-training-guide](https://github.com/sabarish-ss/custom-container-vertexai-training-guide): HTML reference guide with images for custom-container Vertex AI training.

**Single-notebook LangGraph labs**
- [autonomous-agent](https://github.com/sabarish-ss/autonomous-agent): Policy guardrails, HITL interrupts, and tau-bench-style `pass@k`.
- [enterprise-search](https://github.com/sabarish-ss/enterprise-search): Grounded RAG with citations and MRR/Recall.
- [document-intelligence](https://github.com/sabarish-ss/document-intelligence): Contract JSON extraction with field P/R.
- [conversation-intelligence](https://github.com/sabarish-ss/conversation-intelligence): Diarized audio to structured JSON.

**Earlier DS & analytics notebooks (2024-2025)**
- *Risk, churn & fraud:* [loan-default-analysis](https://github.com/sabarish-ss/loan-default-analysis), [Predictive-Analysis-for-Fraudulent-Transactions](https://github.com/sabarish-ss/Predictive-Analysis-for-Fraudulent-Transactions), [telecom_churn](https://github.com/sabarish-ss/telecom_churn), [ola_driver_attrition_analysis](https://github.com/sabarish-ss/ola_driver_attrition_analysis).
- *Business, recommenders & exploratory:* [ecommerce_business_analytics](https://github.com/sabarish-ss/ecommerce_business_analytics), [content-based-recommender-system](https://github.com/sabarish-ss/content-based-recommender-system), [LoanDataAnalytics](https://github.com/sabarish-ss/LoanDataAnalytics), [NPS-Analysis-with-NumPy](https://github.com/sabarish-ss/NPS-Analysis-with-NumPy).

</details>

---

**Building something where confident guesses are expensive?** Happy to compare notes on hybrid retrieval, release-gating evals, or probability routing: [sabarish.analytics@gmail.com](mailto:sabarish.analytics@gmail.com) · [LinkedIn](https://www.linkedin.com/in/sabarish-ss/) · [Portfolio](https://sabarish-ss.github.io)
