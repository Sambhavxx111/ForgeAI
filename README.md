# ForgeAI — The Agent That Builds Agents

ForgeAI is a trustworthy, document-grounded **agent factory**, not a chatbot. Give it a brief plus a document folder and it creates a declarative agent, evidence-backed tests, an iterative scorecard, and an honest report. The design is generic: no HR or procurement conditionals exist in production code.

## Architecture

```mermaid
flowchart LR
 B[Brief + documents] --> I[Intake & ingestion]
 I --> G[Groundability guard]
 G --> A[Declarative agent generator]
 A --> R[RAG runner]
 R --> E[Evidence-backed evaluation generator]
 E --> J[Hybrid deterministic judge]
 J --> O[Targeted bounded optimizer]
 O -->|max 3 iterations| Q[Artifacts & quality report]
```

## Install

Python 3.11+ is required.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
```

If Python is not on `PATH`, replace `python` with its absolute executable path. ForgeAI itself does not require a global install.

The default provider is deterministic and needs no model/API key. It is deliberately extractive so it never invents a fluent answer. For GenAI mode, install Ollama, run `ollama pull llama3.2:3b`, set `FORGEAI_LLM_PROVIDER=ollama`, and set `FORGEAI_MODEL=llama3.2:3b`. Optional semantic retrieval uses `sentence-transformers` plus `faiss-cpu` when `FORGEAI_RETRIEVAL_MODE=semantic`; set `FORGEAI_LLM_JUDGE=1` to enable the structured Ollama semantic judge. Every report records whether those calls actually succeeded rather than treating configuration as usage.

## Execution Modes

Gemini is the convenient GenAI mode: install dependencies, place `GEMINI_API_KEY` in an uncommitted `.env`, set `FORGEAI_LLM_PROVIDER=gemini`, and optionally set `FORGEAI_GEMINI_MODEL`. Ollama is the fully local GenAI mode. Fallback is dependency-light deterministic TF-IDF retrieval plus extractive answers. In either GenAI mode, the architecture remains semantic retrieval → grounded generation → hybrid evaluation → critic → targeted optimizer. Gemini is recorded as active only after a successful provider call.

## Run

```powershell
python main.py factory --brief (Get-Content -Raw demos/hr_policy/brief.txt) --docs demos/hr_policy/documents --output runs/hr_policy
python main.py factory --brief (Get-Content -Raw demos/procurement/brief.txt) --docs demos/procurement/documents --output runs/procurement
python main.py factory --brief "Build a policy assistant for students" --docs .\unknown_docs --output .\runs\unseen
streamlit run app.py
```

Each run writes `requirements.json`, `document_inventory.json`, `groundability.json`, `agent_definition.json`, `evals.json`, `iterations/`, `final_scorecard.json`, and `quality_report.md`.

## Engineering decisions

- Pydantic contracts validate requirements, agents, evaluations, responses and judge results.
- Ingestion supports TXT, Markdown, CSV, PDF and DOCX; chunks retain filename, type, location and chunk ID.
- The guard labels every inferred capability supported, partial, or unsupported before agent generation.
- Retrieval is local lexical TF-IDF-like cosine scoring, with a replaceable boundary for semantic embeddings. Default behavior refuses missing evidence.
- The judge is hybrid-ready but its current deterministic checks are always authoritative: source, literal fact coverage, citation presence and refusal correctness. This avoids LLM verbosity/self-preference bias.
- Optimisation is bounded to three iterations and only changes a parameter relevant to classified failures.

## Repository layout

```text
forgeai/{intake,ingestion,grounding,generation,retrieval,tools,evaluation,judging,optimization,runtime,reporting,schemas}
demos/{hr_policy,procurement}/documents
prompts/              # generic LLM templates
tests/                # deterministic component tests
main.py               # CLI
app.py                # Streamlit interface
```

## Limitations and future work

The shipped runnable fallback uses extractive answers and lexical retrieval. Add a sentence-transformers/FAISS adapter and an Ollama JSON provider for stronger semantic matching and fluent answers; keep the existing deterministic evidence gate. Weather is registered but network dependent. PDF/DOCX readers are optional packages and corrupt files are recorded as inventory warnings. Screenshots can be added after running the Streamlit UI.
