<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/masthead-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/masthead-light.svg">
    <img alt="Sabarish S — AI Engineer" src="./assets/masthead-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://sabarish-ss.github.io">Portfolio</a> &nbsp;&middot;&nbsp;
  <a href="https://decision-systems-ss.vercel.app">Decision Systems</a> &nbsp;&middot;&nbsp;
  <a href="https://sabarish-ss.github.io/continuous-learning/">Field Notes</a> &nbsp;&middot;&nbsp;
  <a href="https://www.linkedin.com/in/sabarish-ss/">LinkedIn</a> &nbsp;&middot;&nbsp;
  <a href="mailto:sabarish.analytics@gmail.com">Email</a>
</p>

<p align="center">
  <sub>AI Engineer focused on <b>calibrated decision gates, explicit failure boundaries, and systems you can inspect.</b></sub>
</p>

---

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/schematic-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/schematic-light.svg">
    <img alt="How the core AI systems interlock" src="./assets/schematic-dark.svg" width="100%">
  </picture>
</p>

### Selected Work

| Repository | Problem &amp; Tradeoff | Known Limit / Scope |
| :--- | :--- | :--- |
| **[`rag-guard-pg`](https://github.com/sabarish-ss/rag-guard-pg)** | Hybrid retrieval (`pgvector` HNSW + `tsvector` GIN fused via SQL RRF) and MCP inside one Postgres instance — simpler Docker ops over multi-DB scale, with explicit refusal when relevance drops. | *Golden-eval pattern.* Benchmark deltas aren't wired into CI yet. |
| **[`llm-evals-order-cancel-agent`](https://github.com/sabarish-ss/llm-evals-order-cancel-agent)** | Evaluation harness + judge rubric beside a zero-API-key `--mock` mode (`3/3 mock CI PASS`) — fast deterministic release gates over live-model PR coverage. | *Mock-CI gate.* Catches harness &amp; wiring regressions, not live LLM drift. |
| **[`decision-system`](https://github.com/sabarish-ss/decision-system)** | Single-pass calibrated probability scoring (`gemini-decision-1`, `0` output tokens) with `decision_kit/` (`8 .py`), `11` notebooks, and a live Next.js workbench (**[decision-systems-ss.vercel.app](https://decision-systems-ss.vercel.app)**, `POST /api/decide` + `GET /api/health`). | *Live BYOK workbench.* Requires a Google AI Studio key (`sessionStorage`); BBC benchmark stays offline. |
| **[`InfraBuild-GCP`](https://github.com/sabarish-ss/InfraBuild-GCP)** | Declarative Terraform (`dev`/`qa`/`prod`), BigQuery, Vertex AI, and Cloud Run pipeline with `6` automated tests and Docker — reproducible infra over console clicks. | *IaC blueprint.* Default branch is `dev`. |
| **[`ontology`](https://github.com/sabarish-ss/ontology)** | 6-notebook visual field guide turning abstract ontologies and structured schemas into flowcharts and runnable examples. | *Visual guide.* Teaching artifact, not a runtime package. |
| **[`continuous-learning`](https://github.com/sabarish-ss/continuous-learning)** | Interactive AI engineering study guides and structured notes published live on **[GitHub Pages](https://sabarish-ss.github.io/continuous-learning/)**. | *Live reference hub.* Continuously edited. |

### Where Recent Focus Goes

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/focus-radar-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/focus-radar-light.svg">
    <img alt="Public repo focus distribution radar" src="./assets/focus-radar-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/terrain-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/terrain-light.svg">
    <img alt="28-week public contribution terrain" src="./assets/terrain-dark.svg" width="100%">
  </picture>
</p>

### How I Think About Building

- **Build the check before the prompt.** Authorization, retries, schema validation, and refusal thresholds live in code and SQL — not polite system instructions.
- **State constraints plainly.** Mock CI, notebook benchmarks, and course-derived labs are labeled as what they are. Trust compounds faster than hype.
- **Keep surfaces small and runnable.** Local Docker Postgres, zero-key mock runs, and explicit trade-offs beat fragile multi-vendor glue.

<details>
<summary><b>Vault archive: open-weights benchmark, course labs &amp; notebooks</b></summary>

<br/>

- **[`sovereign-ai`](https://github.com/sabarish-ss/sovereign-ai)** — *Open-weights benchmark notebook.* Runs `Qwen/Qwen2.5-3B-Instruct` head-to-head against frontier API baselines to measure ownership, cost, and quality trade-offs.
- **[`multi-agent-system`](https://github.com/sabarish-ss/multi-agent-system)** — *Course-derived Google ADK &amp; MCP study lab* (`19` single-agent folders, `7` numbered notes + `index.md`): tools, callbacks, SQLite sessions/memory, MCP shell approvals, SSE streaming.
- **[`mlops-template-v1`](https://github.com/sabarish-ss/mlops-template-v1)** · **[`custom-container-vertexai-training-guide`](https://github.com/sabarish-ss/custom-container-vertexai-training-guide)** — Reusable GCP MLOps templates and custom Docker Vertex AI training notes.
- **Single-notebook Colab labs:** [`enterprise-search`](https://github.com/sabarish-ss/enterprise-search) · [`document-intelligence`](https://github.com/sabarish-ss/document-intelligence) · [`conversation-intelligence`](https://github.com/sabarish-ss/conversation-intelligence) · [`autonomous-agent`](https://github.com/sabarish-ss/autonomous-agent)

</details>

---

<sub>`sabarish-ss` &middot; `46` public repos (`8` Python; subset featured above) &middot; `202` public commits / `223` snapshot contribs (`242` live calendar, 12m rolling drift) &middot; Bangalore</sub>
