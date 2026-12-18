# ForgeAI Quality Report

**Generated:** 2026-12-18T15:22:21.597372

## Brief
Build an assistant that helps ship operations staff find spare parts, understand procurement rules and estimate order costs.


## Outcome
Final score: **100%** (20/20 passed). This score is measured by deterministic grounding, fact-coverage, refusal, and citation checks; it is not inflated by an LLM judge.

## Documents
- parts_catalog.csv: 1 chunks
- procurement_policy.md: 1 chunks
- supplier_guidelines.md: 1 chunks

## Groundability
- Build an assistant that helps ship operations staff find spare parts: UNSUPPORTED — No relevant document evidence found.
- understand procurement rules: PARTIALLY_SUPPORTED — Relevant terms found in supplied sources.
- estimate order costs: PARTIALLY_SUPPORTED — Relevant terms found in supplied sources.

## Final agent
- Tools: calculator, csv_lookup
- Retrieval: {'chunk_size': 700, 'chunk_overlap': 100, 'top_k': 4, 'similarity_threshold': 0.12, 'embedding_model': 'local-tfidf'}

## Evaluations
20 generated cases.

## Iterations
- 0: 0% → 100%; 0 targeted changes

## Remaining weaknesses
No failed deterministic cases. Semantic correctness still requires human review.

## Limitations
The default runner is extractive and lexical. Configure an Ollama/OpenAI-compatible provider for fluent synthesis, then retain the same evidence checks.
