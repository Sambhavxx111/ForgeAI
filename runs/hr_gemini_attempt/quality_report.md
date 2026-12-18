# ForgeAI Quality Report

**Generated:** 2026-12-18T17:34:33.854779

## Brief
Build an assistant for employees that answers questions about leave, attendance and work-from-home policies using our HR documents.


## Runtime
- Execution mode: FALLBACK
- Provider: fallback
- Generation model: extractive deterministic fallback
- Embedding model: local-tfidf
- Retrieval method: local-tfidf
- Judge: deterministic evidence/fact/refusal/citation/tool checks
- LLM-as-judge: False
- Fallback reason: No successful LLM call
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

## Evaluation
Total cases: 20. Category breakdown: {'AMBIGUOUS': 1, 'ANSWERABLE': 8, 'GROUNDING': 6, 'MULTI_DOCUMENT': 1, 'REFUSAL': 4}.
Category results: {'AMBIGUOUS': '1/1', 'ANSWERABLE': '8/8', 'GROUNDING': '6/6', 'MULTI_DOCUMENT': '1/1', 'REFUSAL': '3/4'}.
Quality metrics: {'grounding': 1.0, 'citation': 1.0, 'fact_coverage': 1.0, 'refusal': 0.95, 'tool': 1.0}.

## Performance and changes
No targeted changes required; baseline retained.

## Remaining weaknesses
- refuse-2: HALLUCINATION — Unsupported prompt was not refused.

## Limitations
Fallback mode uses lexical retrieval and extractive answers. Semantic retrieval is optional when sentence-transformers and FAISS are installed. LLM generation and hybrid judging are only recorded when structured provider calls succeed.
