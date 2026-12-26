<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/masthead-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/masthead-light.svg">
    <img alt="Sabarish S — AI Engineer" src="./assets/masthead-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://sabarish-ss.github.io">Portfolio</a> &nbsp;&middot;&nbsp;
  <a href="https://sabarish-ss.github.io/continuous-learning/">Field Notes</a> &nbsp;&middot;&nbsp;
  <a href="https://www.linkedin.com/in/sabarish-ss/">LinkedIn</a> &nbsp;&middot;&nbsp;
  <a href="mailto:sabarish.analytics@gmail.com">Email</a>
</p>

> Building retrieval, evaluation, and decision systems around one rule: **deterministic code enforces what prompts merely ask.**

---

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/schematic-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/schematic-light.svg">
    <img alt="System Schematic and Failure Boundaries" src="./assets/schematic-dark.svg" width="100%">
  </picture>
</p>

### Selected Work

| System | Key Tradeoff | Known Limit | Stack |
| :--- | :--- | :--- | :--- |
| **[`rag-guard-pg`](https://github.com/sabarish-ss/rag-guard-pg)** | Fused `pgvector` HNSW + `tsvector` GIN via SQL RRF in one Postgres instance — simpler Docker ops over multi-DB scale, with explicit refusal guardrails. | Eval benchmark scores not yet published to CI. | Python, Postgres, MCP, FastAPI |
| **[`llm-evals-order-cancel-agent`](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)** | Paired a judge rubric with zero-API-key `--mock` mode — fast deterministic CI gates over live-model PR coverage. | Mock CI catches wiring regressions, not live LLM drift. | Python, LangGraph, `pytest`, Actions |
| **[`decision-system`](https://github.com/sabarish-ss/decision-system)** | Single-pass probability outputs in `decision_kit/` over multi-step agent loops — predictable scoring and inspectable notebooks. | Notebook benchmarks only; no deployed HTTP service yet. | Python, Multimodal, Calibration |
| **[`InfraBuild-GCP`](https://github.com/sabarish-ss/InfraBuild-GCP)** | Declarative Terraform + Cloud Run pipeline with 6 pytest checks — reproducible GCP infra over ad-hoc console deploys. | Default branch is `dev`; `__pycache__` cleanup pending. | GCP, Terraform, Vertex AI, Docker |
| **[`ai-lead-generation`](https://github.com/sabarish-ss/ai-lead-generation)** | Deterministic ICP rules before ML propensity models behind Pydantic contracts — auditable eligibility prior to labeled feedback. | Built on **synthetic data**; no production traffic yet. | FastAPI, Angular 19, Pydantic |

### How I Build

- **Code over prompts** for authorization, retries, schema contracts, and refusal thresholds.
- **Constraints stated plainly** — synthetic datasets, local SQLite state, and mock-mode CI are labeled, never dressed up.
- **Inspectable failure boundaries** — every agent/retrieval pipeline defines what happens when confidence drops or a tool call fails.

<details>
<summary><b>Archive: study labs, course demos &amp; vault notes</b></summary>

<br/>

- **[`multi-agent-system`](https://github.com/sabarish-ss/multi-agent-system)** — *Course-derived Google ADK & MCP study lab* (tool calls, callbacks, SQLite sessions/memory, shell approval prompts, SSE streaming).
- **[`continuous-learning`](https://github.com/sabarish-ss/continuous-learning)** — Interactive AI engineering study guides deployed to **[GitHub Pages](https://sabarish-ss.github.io/continuous-learning/)**.
- **[`ontology`](https://github.com/sabarish-ss/ontology)** — Visual 6-notebook field guide to ontologies and structured schemas.
- **[`mlops-template-v1`](https://github.com/sabarish-ss/mlops-template-v1)** · **[`custom-container-vertexai-training-guide`](https://github.com/sabarish-ss/custom-container-vertexai-training-guide)** — GCP MLOps templates and Vertex AI Docker training notes.
- **Single-notebook Colab labs:** [`enterprise-search`](https://github.com/sabarish-ss/enterprise-search) · [`document-intelligence`](https://github.com/sabarish-ss/document-intelligence) · [`conversation-intelligence`](https://github.com/sabarish-ss/conversation-intelligence) · [`autonomous-agent`](https://github.com/sabarish-ss/autonomous-agent) · [`sovereign-ai`](https://github.com/sabarish-ss/sovereign-ai)

</details>

---

<sub>`sabarish-ss` &middot; 46 public repos &middot; 8 Python repos &middot; Bangalore &middot; updated 2026-12-27</sub>
