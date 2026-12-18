# ForgeAI Quality Report

**Generated:** 2026-12-18T17:06:57.791476

## Brief
Build an assistant for laboratory technicians that answers questions about sample storage and equipment calibration.


## Execution model
- Execution mode: FALLBACK
- Retrieval method: local-tfidf
- Embedding model: local-tfidf
- Generation model: extractive deterministic fallback
- Judge method: deterministic evidence/fact/refusal/citation/tool checks
- LLM-as-judge used: False
- Deterministic checks: grounding, expected fact coverage, refusal correctness, incorrect refusal, citation/source correctness, tool correctness

## Outcome
Baseline: **85%**. Final score: **85%** (17/20 passed).

## Documents
- calibration.md: 1 chunks
- storage.md: 1 chunks

## Groundability
- laboratory technicians sample storage and equipment calibration: PARTIALLY_SUPPORTED — Relevant terms found in supplied sources.

## Final agent
- Tools: none
- Retrieval: {'chunk_size': 700, 'chunk_overlap': 100, 'top_k': 4, 'similarity_threshold': 0.12, 'embedding_model': 'local-tfidf'}

## Evaluations
20 generated cases. Category counts: {'AMBIGUOUS': 1, 'ANSWERABLE': 8, 'GROUNDING': 6, 'MULTI_DOCUMENT': 1, 'REFUSAL': 4}.
Quality metrics: {'grounding': 1.0, 'citation': 1.0, 'fact_coverage': 1.0, 'refusal': 0.85, 'tool': 1.0}.

## Optimization iterations
- 1: 85% → 85%; 1 targeted changes

## Remaining weaknesses
- refuse-1: HALLUCINATION — Unsupported prompt was not refused.
- refuse-3: HALLUCINATION — Unsupported prompt was not refused.
- refuse-4: HALLUCINATION — Unsupported prompt was not refused.

## Limitations
Fallback mode uses lexical retrieval and extractive answers. Ollama generation is used only after a successful structured model call; semantic retrieval and LLM judging remain optional future adapters.
