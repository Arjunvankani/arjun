---
title: "Giving a voice assistant memory without making it creepy"
date: 2026-12-16
tags: [agentic-ai, experiment, memory]
summary: "What I learned building Jack AI, a voice companion that remembers per-user facts across conversations."
---

Jack AI started as a weekend voice assistant and turned into a lesson in memory design. Remembering things is easy. Remembering the *right* things, and being honest about it, is harder.

## Two kinds of memory

- **Short-term:** the current conversation. Kept in the prompt, gone when the session ends.
- **Long-term:** facts worth keeping across sessions. Stored per user in ChromaDB for semantic recall, with structured facts in SQLite.

## Deciding what to remember

Saving every sentence creates noise and privacy risk. After each conversation, a model extracts candidate facts ("prefers vegetarian recipes", "working on a Python project") and only durable, useful ones are saved. Passing moods and one-off details are dropped.

## Recall that helps

At the start of a turn, Jack retrieves a few relevant memories based on what the user just said. Not everything it knows: only what's relevant. A question about dinner pulls food preferences, not the Python project.

## Not being creepy

- Memory is **per user** and never shared across users.
- The user can ask **"what do you remember about me?"** and get a straight answer.
- The user can ask to **forget** something, and it's actually deleted.
- Jack doesn't surprise people by bringing up old details out of nowhere.

## The takeaway

Memory turns an assistant from a tool into something that feels personal. That's exactly why it needs rules: transparency, user control, and restraint about what's stored. Build those in from the start; they're much harder to add later.
