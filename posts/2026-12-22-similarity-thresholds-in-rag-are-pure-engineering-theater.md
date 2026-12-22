---
title: "Similarity thresholds in RAG are pure engineering theater"
date: 2026-12-22
tags: [rag, pgvector, machine-learning]
summary: "Why hardcoded cosine similarity thresholds in vector search create fragile systems, how high-dimensional geometry breaks them, and what to build instead."
---

Almost every RAG implementation I inspect during code reviews has some variation of this line:

`WHERE 1 - (embedding <=> query_embedding) > 0.75`

It looks responsible. It feels like defensive engineering. You are telling your database: "Only return chunks if the vector distance indicates a strong semantic match, so my agent doesn't hallucinate over irrelevant noise."

In practice, that arbitrary float is pure engineering theater. Hardcoded cosine similarity thresholds provide a false sense of safety while silently discarding correct documents and letting hallucinated context pass straight to your LLM.

Here is why static distance thresholds fail in production, and how we handle retrieval gating reliably instead.

## Embedding distance is not a probability

Bi-encoder embedding models map text into high-dimensional vector spaces (typically 768 to 3072 dimensions). In these spaces, cosine similarity does not represent a calibrated probability of relevance. It represents geometric proximity along learned semantic directions.

Two critical phenomena break static thresholds:

1. **Query length and token entropy:** Short, keyword-dense queries ("Aurora failover timeout") compress into very different regions than conversational, verbose queries ("Can you explain how long an Aurora instance takes to failover during maintenance?"). A 3-word query might max out at a similarity score of 0.63 against the exact ground-truth paragraph. A 30-word query filled with corporate boilerplate might score 0.81 against an irrelevant document simply because both share high-frequency administrative phrases.
2. **Cluster density and hubness:** High-dimensional spaces suffer from the "hubness" problem. Certain vector regions are inherently dense, while others are sparse. In dense domains, almost any query scores above 0.75 against hundreds of barely related chunks. In niche domains, direct answers often hover at 0.68.

When you enforce a static cutoff like `0.75`, you create an invisible failure mode: short queries silently return zero results (forcing your agent to give up), while verbose queries pull in plausible-sounding garbage.

## Schema upgrades break your magic numbers

Even if you spend weeks tuning a magic cutoff on a test set, that number is tightly coupled to three fragile variables: the specific embedding model checkpoint, your chunking strategy, and the quantization level of your vector index.

If you switch from an uncompressed vector column to scalar quantization in pgvector or change chunk sizes from 512 to 256 tokens to improve retrieval granularity, the entire distance distribution shifts. A threshold tuned for `text-embedding-3-small` will fail when applied to another model, or even after a minor upstream tokenization change.

Tying production retrieval logic to an absolute geometric distance is the RAG equivalent of hardcoding thread sleep times to manage race conditions.

## What to do instead: oversample and rerank

If you want to filter out irrelevant context, stop asking your vector index to make relevance decisions. Vector search is an approximate retrieval stage, not a precision filter.

In our multi-agent pipelines routing to pgvector on Aurora PostgreSQL, we treat vector search strictly as candidate generation:

```python
# Anti-pattern: Hard distance cutoff in SQL
# SELECT content FROM chunks WHERE 1 - (embedding <=> query) > 0.75 LIMIT 5;

# Resilient pattern: Retrieve top-k candidates, score with a cross-encoder
def retrieve_context(query: str, top_k: int = 25, final_k: int = 5) -> list[Document]:
    candidates = vector_store.similarity_search(query, k=top_k)
    
    # Cross-encoders run full cross-attention over query + document pairs
    ranked_results = reranker.rank(query=query, documents=candidates)
    
    #
