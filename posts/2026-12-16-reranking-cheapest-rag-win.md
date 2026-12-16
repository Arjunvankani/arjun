---
title: "Reranking: the cheapest accuracy win in RAG"
date: 2026-12-16
tags: [rag, llm, production]
summary: "Fast vector search finds candidates; a reranker picks the best ones. Adding one step often fixes more than changing models."
---

Vector search is fast because it compares a query embedding to document embeddings independently. That speed costs precision: it finds passages on the right topic, not always the ones that answer the question.

A reranker fixes that, and it's usually the cheapest upgrade a RAG system can get.

## How it works

1. **Retrieve broadly:** take the top 30 to 50 candidates from vector search, keyword search, or both.
2. **Rerank precisely:** a cross-encoder model reads the query and each candidate together and scores how well the candidate answers the query.
3. **Keep the best:** pass the top 3 to 5 to the LLM.

Because the reranker sees the query and passage together, it catches things embeddings miss: negation, specific numbers, whether the passage actually answers rather than merely mentions the topic.

## Why it helps so much

- The LLM sees **fewer, better passages**, so it's less distracted and cheaper to run.
- **Hybrid search becomes easy:** combine keyword and vector candidates, and let the reranker sort them.
- It improves results **without re-embedding** your whole corpus.

## Costs

Reranking adds latency, since it scores each candidate. Keep the candidate list reasonable, and use a small, fast reranking model. For most applications, the extra fraction of a second is worth it.

## Measure it

Compare hit rate at 3 with and without the reranker on your golden questions. If the right passage moves up from position 8 to position 1 for a meaningful share of questions, you've found your win.

Before upgrading the LLM or the embedding model, try a reranker. It's often the best accuracy gain per hour of work.
