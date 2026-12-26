<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg">
    <img alt="Sabarish S — AI Engineer" src="./assets/hero-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://sabarish-ss.github.io"><img alt="Portfolio" src="https://img.shields.io/badge/Portfolio-sabarish--ss.github.io-0d1117?style=flat-square&logo=googlechrome&logoColor=white"/></a>
  <a href="https://sabarish-ss.github.io/continuous-learning/"><img alt="Learning Hub" src="https://img.shields.io/badge/Knowledge%20Vault-Live%20Notes-6d28d9?style=flat-square&logo=obsidian&logoColor=white"/></a>
  <a href="https://www.linkedin.com/in/sabarish-ss/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-sabarish--ss-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
  <a href="mailto:sabarish.analytics@gmail.com"><img alt="Email" src="https://img.shields.io/badge/Email-sabarish.analytics%40gmail.com-1f2328?style=flat-square&logo=gmail&logoColor=white"/></a>
</p>

<br/>

### `[[01 · highlights]]`

- **`rag-guard-pg`** — MCP-first, self-correcting Hybrid RAG in PostgreSQL (`pgvector` HNSW + `tsvector` GIN fused via SQL RRF), `17` Python modules, Docker, golden eval set, and refusal guardrails.
- **`llm-evals-order-cancel-agent`** — Deterministic eval & CI release-gate suite (**3/3 green GitHub Actions runs**) runnable locally in `< 60s` with **zero API key** (`--mock` mode).
- **`ai-lead-generation`** — Full-stack FastAPI + standalone Angular 19 lead-scoring engine combining deterministic ICP rules with ML propensity models (`25` Python files, `184.5 KB` code).
- **`InfraBuild-GCP`** — Reproducible ML stack on GCP with Terraform IaC, BigQuery, GCS, Vertex AI, Cloud Run, Dockerfile, and `6` test files.
- **`decision-system`** — Original `decision_kit/` library (`8` Python modules + `11` notebooks) turning multimodal inputs into calibrated single-pass probability decisions.
- **`multi-agent-system`** — `19` runnable Google ADK agent implementations covering MCP servers, custom shell approval, SQLite sessions/memory, callbacks, and SSE streaming.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/divider-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/divider-light.svg">
    <img alt="" src="./assets/divider-dark.svg" width="100%">
  </picture>
</p>

### `[[02 · architecture]]`

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/architecture-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/architecture-light.svg">
    <img alt="AI Engineering System Map" src="./assets/architecture-dark.svg" width="100%">
  </picture>
</p>

> Every node above maps to a code-audited public repository — **no empty stubs, no wrapper demos**.

<br/>

### `[[03 · pinned-systems]]`

| System | Engineering Proof | Stack |
| :--- | :--- | :--- |
| **[`rag-guard-pg`](https://github.com/sabarish-ss/rag-guard-pg)** | 17 `.py` modules · `src/` layout · Docker · golden evals · 3 tests | Python · PostgreSQL · `pgvector` · MCP · FastAPI |
| **[`llm-evals-order-cancel-agent`](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)** | Live green CI (`3/3 PASS`) · human labels · judge rubric · mock mode | Python · LangGraph · GitHub Actions · `pytest` |
| **[`ai-lead-generation`](https://github.com/sabarish-ss/ai-lead-generation)** | Full-stack · 25 `.py` files (`184 KB`) · architecture docs · tests | FastAPI · Angular 19 · Pydantic · ML |
| **[`InfraBuild-GCP`](https://github.com/sabarish-ss/InfraBuild-GCP)** | Terraform IaC · Dockerfile · 6 tests · 10-part engineering guide | GCP · Terraform · Vertex AI · Cloud Run |
| **[`decision-system`](https://github.com/sabarish-ss/decision-system)** | `decision_kit/` (`8` `.py` modules) · 11 notebooks · XGB/RF/LR benches | Python · Multimodal · Calibration · Jupyter |
| **[`multi-agent-system`](https://github.com/sabarish-ss/multi-agent-system)** | 64 `.py` files · 19 runnable agents · 13 design notes | Google ADK · MCP · SQLite · SSE · Streamlit |

<details>
<summary><b>Open secondary vault nodes (labs, templates & guides)</b></summary>

<br/>

| Node | Description |
| :--- | :--- |
| **[`continuous-learning`](https://github.com/sabarish-ss/continuous-learning)** | Interactive AI engineering study guides auto-deployed to **[GitHub Pages](https://sabarish-ss.github.io/continuous-learning/)**. |
| **[`ontology`](https://github.com/sabarish-ss/ontology)** | Auto-Ontology: 6-notebook visual field guide to ontologies and structured schemas. |
| **[`mlops-template-v1`](https://github.com/sabarish-ss/mlops-template-v1)** | Reusable GCP MLOps template with `dev`/`qa`/`prod` Terraform tfvars and Docker. |
| **[`custom-container-vertexai-training-guide`](https://github.com/sabarish-ss/custom-container-vertexai-training-guide)** | Step-by-step guide to custom Docker training jobs on Google Vertex AI. |
| **[`enterprise-search`](https://github.com/sabarish-ss/enterprise-search)** | Reference Colab lab: grounded Q&A with inline citations (LangGraph). |
| **[`document-intelligence`](https://github.com/sabarish-ss/document-intelligence)** | Reference Colab lab: structured contract JSON extraction. |
| **[`conversation-intelligence`](https://github.com/sabarish-ss/conversation-intelligence)** | Reference Colab lab: multi-speaker meeting audio → attributed JSON. |
| **[`autonomous-agent`](https://github.com/sabarish-ss/autonomous-agent)** | Reference Colab lab: policy-compliant LangGraph tool guardrails. |
| **[`sovereign-ai`](https://github.com/sabarish-ss/sovereign-ai)** | Reference Colab lab: self-hosted `Qwen2.5-3B-Instruct` vs API baseline. |

</details>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/divider-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/divider-light.svg">
    <img alt="" src="./assets/divider-dark.svg" width="100%">
  </picture>
</p>

### `[[04 · telemetry]]`

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/telemetry-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/telemetry-light.svg">
    <img alt="Verified Public GitHub Telemetry" src="./assets/telemetry-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sabarish-ss/sabarish-ss/snake/github-contribution-grid-snake-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/sabarish-ss/sabarish-ss/snake/github-contribution-grid-snake.svg">
    <img alt="Contribution grid snake" src="https://raw.githubusercontent.com/sabarish-ss/sabarish-ss/snake/github-contribution-grid-snake-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <sub>
    <b>Stack:</b> Python · FastAPI · PostgreSQL / <code>pgvector</code> · LangGraph · MCP · Google ADK · Pydantic · Docker · Terraform · GCP / Vertex AI
  </sub>
</p>

<p align="center">
  <sub>
    <i>Built with discipline: reproducible setups, explicit failure modes, zero leaked secrets.</i>
  </sub>
</p>
