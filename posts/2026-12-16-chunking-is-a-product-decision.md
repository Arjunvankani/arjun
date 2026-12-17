---
title: "Chunking is a product decision, not a preprocessing step"
date: 2026-12-06
tags: [rag, production]
summary: "How you split documents decides what your RAG system can answer. Treat it like a design choice, not a default setting."
---

Most RAG tutorials treat chunking as a line of setup: split every 500 tokens with 50 tokens of overlap, move on. Then the system can't answer basic questions and everyone blames the model.

Chunking decides **what a single retrieved unit means**. That's a product decision.

## Ask what users will ask

Before choosing a chunk size, I list twenty real questions users will ask, and check where the answer lives in the source documents.

- If answers live in **one step of a how-to guide**, chunk by step, and keep the guide's title in each chunk.
- If answers need **a whole policy section**, chunk by section, even if some chunks are long.
- If answers come from **tables**, don't split them at all. A table cut in half is two useless chunks.

## Keep the context that splitting destroys

A chunk that says "Click Save to finish" is useless without knowing which feature it's about. I prepend a short header to every chunk: document title, section path, and product area. It costs a few tokens and fixes a surprising number of retrieval misses.

## Measure it

Chunking choices are testable. With a small golden set of questions and the passages that answer them, you can compare strategies in an afternoon: does the right passage appear in the top 3? Change one thing, rerun, compare.

## My defaults, for what they're worth

- Split on structure first (headings, steps, rows), size second.
- Add a breadcrumb header to every chunk.
- Never split tables or code blocks.
- Re-chunk when the documents change shape, not just when they change content.

Good chunking won't make headlines. It will make your RAG system answer questions.
