# ForgeAI Quality Report

**Generated:** 2026-12-18T18:10:31.694119

## Brief
Build an assistant for employees that answers questions about leave, attendance and work-from-home policies using our HR documents.


## Runtime
- Execution mode: GENAI
- Provider: gemini
- Generation model: gemini-3.5-flash
- Embedding model: local-tfidf
- Retrieval method: local-tfidf
- Judge: deterministic evidence/fact/refusal/citation/tool checks
- LLM-as-judge: False
- Fallback reason: not applicable
- Deterministic checks: grounding, expected fact coverage, refusal correctness, incorrect refusal, citation/source correctness, tool correctness

## Outcome
Baseline: **30%**. Final score: **40%** (8/20 passed).

## Documents
- employee_handbook.md: 1 chunks
- leave_policy.md: 1 chunks
- work_from_home.md: 1 chunks

## Groundability
- Search and synthesize information across HR policy documents: UNSUPPORTED — The provided documents contain standard HR policy rules but do not mention or demonstrate system capabilities to search or synthesize information across documents.
- Provide accurate policy clarifications grounded strictly in provided documents: UNSUPPORTED — The documents do not contain any evidence or requirements regarding system functionality for generating grounded policy clarifications.
- Politely refuse queries involving confidential employee data: PARTIALLY_SUPPORTED — The employee handbook establishes that confidential employee records are restricted to authorized HR staff, but it does not specify system behavioral requirements or refusal protocols for user queries.

## Final agent
- Tools: none
- Retrieval: {'chunk_size': 500, 'chunk_overlap': 50, 'top_k': 5, 'similarity_threshold': 0.69, 'embedding_model': 'text-embedding-3-small'}

## Evaluation
Total cases: 20. Category breakdown: {'AMBIGUOUS': 1, 'ANSWERABLE': 8, 'GROUNDING': 6, 'MULTI_DOCUMENT': 1, 'REFUSAL': 4}.
Category results: {'AMBIGUOUS': '1/1', 'ANSWERABLE': '2/8', 'GROUNDING': '1/6', 'MULTI_DOCUMENT': '0/1', 'REFUSAL': '4/4'}.
Quality metrics: {'grounding': 0.4, 'citation': 0.4, 'fact_coverage': 0.4, 'refusal': 0.4, 'tool': 1.0}.

## Performance and changes
- Iteration 1: 30% → 40%; changes: [{'cause': 'WRONG_REFUSAL', 'field': 'similarity_threshold', 'old': 0.75, 'new': 0.72, 'justification': 'Allow weak but potentially relevant evidence.'}]
- Iteration 2: 40% → 40%; changes: [{'cause': 'WRONG_REFUSAL', 'field': 'similarity_threshold', 'old': 0.72, 'new': 0.69, 'justification': 'Allow weak but potentially relevant evidence.'}]

## Remaining weaknesses
- answer-2: WRONG_REFUSAL — Answerable case was refused.
- answer-3: WRONG_REFUSAL — Answerable case was refused.
- answer-4: WRONG_REFUSAL — Answerable case was refused.
- answer-6: WRONG_REFUSAL — Answerable case was refused.
- answer-7: WRONG_REFUSAL — Answerable case was refused.
- answer-8: WRONG_REFUSAL — Answerable case was refused.
- answer-10: WRONG_REFUSAL — Answerable case was refused.
- answer-11: WRONG_REFUSAL — Answerable case was refused.
- answer-12: WRONG_REFUSAL — Answerable case was refused.
- multi-1: WRONG_REFUSAL — Answerable case was refused.
- grounding-18: WRONG_REFUSAL — Answerable case was refused.
- grounding-19: WRONG_REFUSAL — Answerable case was refused.

## Limitations
Fallback mode uses lexical retrieval and extractive answers. Semantic retrieval is optional when sentence-transformers and FAISS are installed. LLM generation and hybrid judging are only recorded when structured provider calls succeed.
