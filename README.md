# Hi, I'm Sabarish

Applied AI engineer in Bengaluru. I started in project controls at Larsen & Toubro, moved into retail analytics and computer vision at Landmark Group, and now build enterprise RAG, eval pipelines, and GCP ML workflows.

In all three fields, confident guesses break things. Most of my public repos tackle the plumbing: [self-correcting hybrid retrieval](https://github.com/sabarish-ss/rag-guard-pg), [probability scores instead of brittle JSON](https://github.com/sabarish-ss/decision-system), and [eval gates that fail a build](https://github.com/sabarish-ss/llm-evals-order-cancel-agent).

Stack: Python, FastAPI, PostgreSQL (`pgvector`), Milvus, LangGraph, MCP, BigQuery, Vertex AI, Terraform, Docker.

[Portfolio](https://sabarish-ss.github.io) · [Decision Systems](https://decision-systems-ss.vercel.app) · [Study Hub](https://sabarish-ss.github.io/continuous-learning/) · [LinkedIn](https://www.linkedin.com/in/sabarish-ss/) · [Email](mailto:sabarish.analytics@gmail.com)

---

## Things I've built

### [rag-guard-pg](https://github.com/sabarish-ss/rag-guard-pg)

Self-correcting Hybrid RAG on PostgreSQL and `pgvector`, so multiple clients share one retrieval contract instead of duplicating logic. Exposes a single MCP tool (`stdio` or Streamable HTTP) with an optional FastAPI SSE layer. Includes `docker-compose.yml`, `sql/`, and `evals/` for local setup; no hosted demo.

### [decision-system](https://github.com/sabarish-ss/decision-system) · [live demo](https://decision-systems-ss.vercel.app)

Classification and routing without JSON generation. Using `gemini-decision-1`, it runs one forward pass over multimodal inputs and returns a probability from `0.01` to `0.99` with zero output tokens and no parsing. Includes `decision_kit/`, `notebooks/`, and the Next.js app behind the live demo (bring your own Google AI Studio key).

### [llm-evals-order-cancel-agent](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)

CI/CD release-gating and eval suite for a LangGraph/LangChain customer-support agent (`.github/`, `tests/`, `tutorial.md`). Run from the repo root in under a minute with no API key:

```bash
PYTHONPATH=src python -m order_cancel_agent.run_evals --mock
```

```powershell
$env:PYTHONPATH="src"; python -m order_cancel_agent.run_evals --mock
```

Returns `10/10 PASS` and `GATE: PASS`. `--mock` catches harness and wiring regressions, not live LLM drift.

### [InfraBuild-GCP](https://github.com/sabarish-ss/InfraBuild-GCP) (`dev` branch · blueprint)

GCP ML blueprint separating infra, training, and serving (no live endpoint, no `main` branch). Terraform provisions `dev`/`qa`/`prod` environments (GCS buckets, BigQuery, Artifact Registry, IAM); the Python pipeline runs data → BigQuery → GCS → feature engineering → training → GCS model artifact; serving is a Dockerized FastAPI API for Cloud Run. Start with `GUIDE/` and `ml-repo-architecture-v2.svg`.

### [ontology](https://github.com/sabarish-ss/ontology)

Six visual notebooks (~20 min) testing whether an explicit semantic layer beats raw query access for LLM analytics. Covers a semantic compiler, ReAct SQL guardrails, an MCP answerability engine, a raw-vs-ontology benchmark, and leanness and scaling (`ontology_engine.py`, `mcp_server.py`).

### [continuous-learning](https://github.com/sabarish-ss/continuous-learning) · [live site](https://sabarish-ss.github.io/continuous-learning/)

Interactive AI engineering study guides, Markdown notes, and video transcripts, auto-deployed to GitHub Pages on push to `main`.

---

## Background

**Applied AI Engineer / Data Scientist** (Dec 2025 to present)
Evidence-linked document automation (BRDs/FS/TS), multi-tenant enterprise search (BM25 + dense vectors, reranking, Milvus, semantic caching up to 90% faster on repeat queries in internal tests), self-service AutoML, and GCP demand forecasting for a U.S. utility client.

**Retail Analytics & AI, Landmark Group Data Labs** (Oct 2024 to Nov 2025)
Vertex AI and BigQuery ML demand forecasting across 200+ retail SKUs (+15% accuracy over baseline), image-embedding catalog similarity across 180K+ product images (40% less manual review), RFM customer segmentation, and governed Text-to-SQL. Two Data Labs Spot Awards (Q3 and Q4 FY 2024-25).

**Project Controls & Planning, Larsen & Toubro** (Jun 2022 to Dec 2023)
Coordinated 3,000+ schedule activities on a ₹2,000 crore residential project using Monte Carlo analysis for schedule uncertainty, 4D BIM, and Power BI reporting (40% faster weekly executive reporting cycle).

### Education

- Scaler Specialized Program in Data Science & ML (2023 to 2024): Top 1% nationwide, 100% problem-solving score (Jul 2024)
- PGP, Advanced Construction Management, NICMAR Hyderabad (2020 to 2022): CGPA 9.37
- B.E., Civil Engineering, SSN College of Engineering Chennai (2016 to 2020): CGPA 7.74

---

<details>
<summary><b>Smaller labs, guides & older notebooks (2024-2025)</b></summary>

**Labs & guides**
- [sovereign-ai](https://github.com/sabarish-ss/sovereign-ai): Local `Qwen/Qwen2.5-3B-Instruct` vs API baseline, LoRA/QLoRA fine-tuning, quantization, vLLM serving, and volume crossover cost math.
- [multi-agent-system](https://github.com/sabarish-ss/multi-agent-system): Course-derived Google ADK and MCP study lab (19 demos, 7 notes on tools, callbacks, sessions/memory, structured output, and state).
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

Questions on retrieval, evals, probability scoring, or any repo above: [sabarish.analytics@gmail.com](mailto:sabarish.analytics@gmail.com) or [LinkedIn](https://www.linkedin.com/in/sabarish-ss/).
