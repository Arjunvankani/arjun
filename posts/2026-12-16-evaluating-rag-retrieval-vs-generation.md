---
title: "Evaluating RAG: measure retrieval and generation separately"
date: 2026-12-06
tags: [rag, evals, llm]
summary: "When a RAG answer is wrong, you need to know whether the search failed or the model did. Separate metrics tell you."
---

A RAG system has two jobs: find the right passages, then answer from them. When an answer is wrong, the fix depends on which job failed. So I measure them separately.

## Retrieval metrics

For each test question, I record which passages contain the answer. Then:

- **Hit rate at k:** is a correct passage in the top k results?
- **Rank of the first correct passage:** higher is better (often summarised as MRR).
- **Precision:** how much of what we retrieve is actually relevant? Irrelevant passages distract the model.

If retrieval fails, no prompt will save the answer. Fix chunking, embeddings, filters, hybrid search or reranking.

## Generation metrics

Given the right passages, does the model answer well?

- **Correctness:** does the answer contain the expected facts?
- **Faithfulness:** is every claim supported by the retrieved text?
- **Citation accuracy:** do the cited passages actually support the claims?
- **Refusal correctness:** when the answer isn't in the passages, does it say so?

If retrieval succeeded but generation failed, look at the prompt, the model, or the amount of context.

## Test with fixed retrieval

A useful trick: run generation tests with the **known-correct passages** supplied directly. This isolates the model from search quality.

## The dataset

Real questions, the passages that answer them, the expected facts, and some questions that **can't** be answered from your documents. Those last ones are where hallucinations show up.

"The RAG is bad" isn't actionable. "Retrieval hit rate is fine, faithfulness dropped after the prompt change" is.
