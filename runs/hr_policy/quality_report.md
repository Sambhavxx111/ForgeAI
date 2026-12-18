# ForgeAI Quality Report

**Generated:** 2026-12-18T15:22:21.069912

## Brief
Build an assistant for employees that answers questions about leave, attendance and work-from-home policies using our HR documents.


## Outcome
Final score: **100%** (20/20 passed). This score is measured by deterministic grounding, fact-coverage, refusal, and citation checks; it is not inflated by an LLM judge.

## Documents
- employee_handbook.md: 1 chunks
- leave_policy.md: 1 chunks
- work_from_home.md: 1 chunks

## Groundability
- Build an assistant for employees that answers questions about leave: PARTIALLY_SUPPORTED — Relevant terms found in supplied sources.
- attendance: SUPPORTED — Relevant terms found in supplied sources.
- work-from-home policies using our HR documents: PARTIALLY_SUPPORTED — Relevant terms found in supplied sources.

## Final agent
- Tools: none
- Retrieval: {'chunk_size': 700, 'chunk_overlap': 100, 'top_k': 4, 'similarity_threshold': 0.12, 'embedding_model': 'local-tfidf'}

## Evaluations
20 generated cases.

## Iterations
- 0: 0% → 100%; 0 targeted changes

## Remaining weaknesses
No failed deterministic cases. Semantic correctness still requires human review.

## Limitations
The default runner is extractive and lexical. Configure an Ollama/OpenAI-compatible provider for fluent synthesis, then retain the same evidence checks.
