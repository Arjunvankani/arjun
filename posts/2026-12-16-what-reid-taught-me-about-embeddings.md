---
title: "What person re-identification taught me about embeddings"
date: 2026-12-16
tags: [computer-vision, research, embeddings]
summary: "Before LLMs, my research was about recognising the same person across cameras. The lessons transfer directly to RAG."
---

During my master's, I worked on person re-identification: given a person seen on one surveillance camera, find them again on another camera, at a different angle, in different light.

It seems far from LLM agents. It isn't.

## The core idea is the same

Re-ID models turn each image of a person into an embedding, a vector, so that two images of the same person are close and images of different people are far apart. RAG does the same with text: questions and the passages that answer them should be close.

## Lessons that transferred

**Your embedding is only as good as its training signal.** In re-ID, a model trained on one camera network can fail badly on another. In RAG, a general embedding model can fail on your company's jargon. Domain shift is real in both.

**Hard negatives teach the most.** In re-ID, the useful training examples are different people wearing similar clothes. In retrieval, it's passages that look relevant but aren't. Those are what you should test and tune with.

**Ranking metrics beat accuracy.** Re-ID is evaluated on whether the right match appears in the top few results. That's exactly how I evaluate retrieval now: is the right passage in the top 3?

**Tracking adds context.** We combined appearance with tracking (Deep SORT) to follow people over time. In agents, conversation history plays the same role: what came before helps you interpret what you see now.

## Why this matters for my work now

When a retriever misbehaves, I think about it the way I learned in that lab: what does the embedding space look like, where are the hard negatives, and how is ranking measured? It's the same problem in a different costume.
