# ForgeAI Quality Report

**Generated:** 2026-12-18T17:09:11.597979

## Brief
Build an assistant for employees that answers questions about leave, attendance and work-from-home policies using our HR documents.


## Execution model
- Execution mode: FALLBACK
- Retrieval method: local-tfidf
- Embedding model: local-tfidf
- Generation model: extractive deterministic fallback
- Judge method: deterministic evidence/fact/refusal/citation/tool checks
- LLM-as-judge used: False
- Deterministic checks: grounding, expected fact coverage, refusal correctness, incorrect refusal, citation/source correctness, tool correctness

## Outcome
Baseline: **95%**. Final score: **95%** (19/20 passed).

## Documents
- employee_handbook.md: 1 chunks
- leave_policy.md: 1 chunks
- work_from_home.md: 1 chunks

## Groundability
- leave policies: SUPPORTED — Relevant terms found in supplied sources.
- attendance policies: SUPPORTED — Relevant terms found in supplied sources.
- work-from-home policies: PARTIALLY_SUPPORTED — Relevant terms found in supplied sources.

## Final agent
- Tools: none
- Retrieval: {'chunk_size': 700, 'chunk_overlap': 100, 'top_k': 4, 'similarity_threshold': 0.12, 'embedding_model': 'local-tfidf'}

## Evaluations
20 generated cases. Category counts: {'AMBIGUOUS': 1, 'ANSWERABLE': 8, 'GROUNDING': 6, 'MULTI_DOCUMENT': 1, 'REFUSAL': 4}.
Category results: {'AMBIGUOUS': '1/1', 'ANSWERABLE': '8/8', 'GROUNDING': '6/6', 'MULTI_DOCUMENT': '1/1', 'REFUSAL': '3/4'}.
Quality metrics: {'grounding': 1.0, 'citation': 1.0, 'fact_coverage': 1.0, 'refusal': 0.95, 'tool': 1.0}.

## Optimization iterations
- 1: 95% → 95%; 1 targeted changes

## Remaining weaknesses
- refuse-2: HALLUCINATION — Unsupported prompt was not refused.

## Limitations
Fallback mode uses lexical retrieval and extractive answers. Ollama generation is used only after a successful structured model call. Semantic retrieval is available when sentence-transformers and FAISS are installed and requested; LLM judging is not yet implemented.
