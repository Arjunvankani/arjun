---
title: "Embeddings: the idea behind search, RAG and recommendations"
date: 2026-12-10
tags: [llm, machine-learning, explainer]
summary: "An embedding turns text or images into a list of numbers where similar meanings sit close together."
---

If you understand embeddings, you understand the core of semantic search, RAG, recommendations, clustering and a good part of computer vision.

## What an embedding is

An embedding is a list of numbers, a vector, that represents the meaning of something: a sentence, a document, an image, a product. A model produces it.

The useful property: **similar things get similar vectors.** "How do I reset my password?" and "I forgot my login" end up close together, even though they share almost no words.

## How it's used

- **Semantic search:** embed the query, find the documents with the closest vectors.
- **RAG:** that same search finds the passages you give an LLM before it answers.
- **Clustering:** group similar support tickets or reviews automatically.
- **Deduplication:** find near-identical items.
- **Recommendations:** "users who liked this also liked" via nearby vectors.
- **Images:** models like CLIP put images and text in the same space, so you can search photos with words.

## Measuring closeness

Usually cosine similarity: how much two vectors point in the same direction. A vector database or a library like FAISS finds the nearest neighbours quickly, even among millions.

## Things that bite

- **Domain mismatch:** a general embedding model may not understand your jargon. Test on your data.
- **Mixing models:** vectors from different embedding models aren't comparable. Re-embed everything if you switch.
- **Long text:** one vector for a long document blurs its meaning. That's why we chunk.
- **Similar isn't always relevant:** a passage can be on-topic but not answer the question. Reranking helps.

The "embedding map" on my homepage is a visual version of this idea: projects placed so similar work sits close together.
