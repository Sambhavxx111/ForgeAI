# ForgeAI Quality Report

**Generated:** 2026-12-18T17:32:03.378661

## Brief
Build an assistant that helps ship operations staff find spare parts, understand procurement rules and estimate order costs.


## Runtime
- Execution mode: FALLBACK
- Provider: fallback
- Generation model: extractive deterministic fallback
- Embedding model: local-tfidf
- Retrieval method: local-tfidf
- Judge: deterministic evidence/fact/refusal/citation/tool checks
- LLM-as-judge: False
- Fallback reason: not applicable
- Deterministic checks: grounding, expected fact coverage, refusal correctness, incorrect refusal, citation/source correctness, tool correctness

## Outcome
Baseline: **70%**. Final score: **70%** (14/20 passed).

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
- Retrieval: {'chunk_size': 700, 'chunk_overlap': 100, 'top_k': 6, 'similarity_threshold': 0.12, 'embedding_model': 'local-tfidf'}

## Evaluation
Total cases: 20. Category breakdown: {'AMBIGUOUS': 1, 'ANSWERABLE': 8, 'GROUNDING': 5, 'MULTI_DOCUMENT': 1, 'REFUSAL': 4, 'TOOL': 1}.
Category results: {'AMBIGUOUS': '1/1', 'ANSWERABLE': '8/8', 'GROUNDING': '1/5', 'MULTI_DOCUMENT': '0/1', 'REFUSAL': '3/4', 'TOOL': '1/1'}.
Quality metrics: {'grounding': 0.75, 'citation': 0.75, 'fact_coverage': 0.775, 'refusal': 0.9, 'tool': 1.0}.

## Performance and changes
- Iteration 1: 70% → 70%; changes: [{'cause': 'RETRIEVAL_MISS', 'field': 'top_k', 'old': 4, 'new': 6, 'justification': 'Broaden evidence recall within configured bounds.'}, {'cause': 'HALLUCINATION', 'field': 'hallucination_handling', 'old': 'Refuse unsupported factual claims instead of guessing.', 'new': 'Refuse unless retrieved evidence directly supports every factual claim.', 'justification': 'Strengthen evidence gate.'}]

## Remaining weaknesses
- answer-1: WRONG_REFUSAL — Answerable case was refused.
- answer-4: RETRIEVAL_MISS — Expected source was not retrieved.
- answer-7: RETRIEVAL_MISS — Expected source was not retrieved.
- answer-10: RETRIEVAL_MISS — Expected source was not retrieved.
- refuse-4: HALLUCINATION — Unsupported prompt was not refused.
- multi-1: RETRIEVAL_MISS — Expected source was not retrieved.

## Limitations
Fallback mode uses lexical retrieval and extractive answers. Semantic retrieval is optional when sentence-transformers and FAISS are installed. LLM generation and hybrid judging are only recorded when structured provider calls succeed.
