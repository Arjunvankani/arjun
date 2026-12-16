---
title: "pgvector or a dedicated vector database? What I'd pick for a small team"
date: 2026-12-16
tags: [rag, architecture, production]
summary: "For most teams already on Postgres, pgvector is the boring, correct first choice. Here's when I'd move off it."
---

Every RAG project hits this question in week one: do we add a vector database, or put embeddings in the Postgres we already have?

My default answer is **pgvector**, and I want to explain why it's not just laziness.

## What you get for free with Postgres

- **One source of truth.** Your documents, their metadata, permissions and embeddings live in the same rows. No sync job between two systems that can drift apart.
- **Filters that just work.** "Only search this customer's documents, published after March, in English" is a normal `WHERE` clause. In many vector stores, metadata filtering is where performance and correctness get weird.
- **Transactions.** When a document is updated, the text and the embedding change together, or not at all.
- **Operations you already know.** Backups, replicas, monitoring, access control. Your team has done all of this before.

## When it starts to hurt

pgvector is not magic. I'd start looking elsewhere when:

1. You have **tens of millions of vectors** and need low-latency approximate search under heavy concurrent load.
2. Index builds start competing with your transactional workload on the same database.
3. You need features like built-in hybrid ranking or multi-vector documents and don't want to build them yourself.

Even then, my first move would be a separate Postgres instance for retrieval before switching technology entirely.

## The real decision

The vector store is rarely what makes RAG good or bad. Chunking, metadata, reranking and evaluation matter far more. Pick the option that lets you spend your time on those. For a small team already on Postgres, that's almost always pgvector.
