---
title: "A fully local RAG server with Ollama and FAISS"
date: 2026-12-13
tags: [rag, experiment, privacy]
summary: "Notes from AI-Network, a RAG server where the model, embeddings and documents never leave the machine."
---

Some documents should never be sent to a cloud API. For AI-Network, I wanted a question-answering server that runs entirely on one machine: local model, local embeddings, local index.

## The stack

- **Ollama** to run an open model locally.
- **FAISS** for the vector index.
- **FastAPI** for the API.
- **Socket.IO** to stream live network metrics into the system, so it can answer questions about what's happening right now, not only about static documents.

## What surprised me

**Small models are fine for grounded answers.** When the right passages are retrieved, a small local model answers well. The hard part is retrieval, not generation.

**Embedding quality matters more locally.** You can't throw a giant embedding model at everything on modest hardware. Choosing a good small embedding model and chunking carefully made a bigger difference than the LLM.

**Mixing live data and documents needs clear labels.** When the model sees both "the manual says latency should be under 50 ms" and "current latency: 120 ms", it needs to know which is which. I label every piece of context with its source and timestamp.

**Streaming makes it feel fast.** Local generation is slower than cloud APIs. Streaming tokens as they're produced makes the wait feel much shorter.

## When local makes sense

Not always. Cloud models are stronger and easier. But for sensitive documents, air-gapped environments, or predictable costs, a local RAG server is very practical now. The tooling has caught up.
