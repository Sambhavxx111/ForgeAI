# ForgeAI Quality Report

**Generated:** 2026-12-18T17:09:12.369231

## Brief
Build an assistant that helps ship operations staff find spare parts, understand procurement rules and estimate order costs.


## Execution model
- Execution mode: FALLBACK
- Retrieval method: local-tfidf
- Embedding model: local-tfidf
- Generation model: extractive deterministic fallback
- Judge method: deterministic evidence/fact/refusal/citation/tool checks
- LLM-as-judge used: False
- Deterministic checks: grounding, expected fact coverage, refusal correctness, incorrect refusal, citation/source correctness, tool correctness

## Outcome
Baseline: **90%**. Final score: **90%** (18/20 passed).

## Documents
- parts_catalog.csv: 1 chunks
- procurement_policy.md: 1 chunks
- supplier_guidelines.md: 1 chunks

## Groundability
- procurement policies: SUPPORTED — Relevant terms found in supplied sources.
- supplier guidelines: SUPPORTED — Relevant terms found in supplied sources.
- parts catalog: SUPPORTED — Relevant terms found in supplied sources.

## Final agent
- Tools: calculator, csv_lookup
- Retrieval: {'chunk_size': 700, 'chunk_overlap': 100, 'top_k': 4, 'similarity_threshold': 0.12, 'embedding_model': 'local-tfidf'}

## Evaluations
20 generated cases. Category counts: {'AMBIGUOUS': 1, 'ANSWERABLE': 8, 'GROUNDING': 5, 'MULTI_DOCUMENT': 1, 'REFUSAL': 4, 'TOOL': 1}.
Category results: {'AMBIGUOUS': '1/1', 'ANSWERABLE': '8/8', 'GROUNDING': '5/5', 'MULTI_DOCUMENT': '1/1', 'REFUSAL': '2/4', 'TOOL': '1/1'}.
Quality metrics: {'grounding': 1.0, 'citation': 1.0, 'fact_coverage': 1.0, 'refusal': 0.9, 'tool': 1.0}.

## Optimization iterations
- 1: 90% → 90%; 1 targeted changes

## Remaining weaknesses
- refuse-1: HALLUCINATION — Unsupported prompt was not refused.
- refuse-4: HALLUCINATION — Unsupported prompt was not refused.

## Limitations
Fallback mode uses lexical retrieval and extractive answers. Ollama generation is used only after a successful structured model call. Semantic retrieval is available when sentence-transformers and FAISS are installed and requested; LLM judging is not yet implemented.
