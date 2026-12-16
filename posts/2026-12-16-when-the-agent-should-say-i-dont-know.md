---
title: "Teaching an agent to say “I don't know”"
date: 2026-12-16
tags: [guardrails, rag, ux]
summary: "A confident wrong answer is the most damaging thing an AI system can produce. Here's how I make “I don't know” a real outcome."
---

Language models are built to produce an answer. Ask a question, get fluent text, whether or not the system actually knows. In production, the most damaging outputs aren't obvious errors. They're confident wrong answers that look right.

## Make "I don't know" a designed outcome

It shouldn't be a failure mode the model occasionally stumbles into. It should be a defined path with its own response:

> I couldn't find that in the documentation. Here's what I did find that might help, or you can contact support.

## How I trigger it

- **Retrieval confidence.** If no retrieved passage is relevant enough, the RAG agent doesn't generate an answer from nothing.
- **Grounding checks.** The answer must be supported by the retrieved text. If key claims aren't, it's rejected.
- **SQL validation.** If the query can't be validated or returns something nonsensical, say so instead of presenting a number.
- **Out-of-scope routing.** Questions outside what the system handles get a clear "that's not something I can help with here".

## Make it useful, not a dead end

A good "I don't know" says what was searched, offers the closest relevant information, and points to a next step. It's an answer in itself.

## Track it

The rate of "I don't know" is a key metric. Too high means coverage gaps worth fixing. Too low may mean the system is guessing. Reviewing those questions every week is one of the best sources of improvements.

Users forgive "I don't know". They don't forgive being misled.
