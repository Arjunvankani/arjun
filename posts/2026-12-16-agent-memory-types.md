---
title: "Agent memory: working, episodic and semantic, and what to store"
date: 2026-12-16
tags: [agentic-ai, memory, llm]
summary: "Memory makes agents feel personal and capable. Designing it badly makes them confused, expensive and creepy."
---

"Give the agent memory" sounds like one feature. In practice it's several different things, borrowed loosely from how psychologists describe human memory.

## Working memory

What the agent is dealing with right now: the current conversation, recent tool results, the plan. It lives in the context window, and it's limited. The main job here is trimming and summarising so the important parts stay visible.

## Episodic memory

Records of past interactions: "Last week the user asked about Diwali campaign performance." Useful for continuity and for learning from past successes and failures. Stored as summaries, retrieved when relevant.

## Semantic memory

Durable facts: "The user's company sells in Gujarat and Maharashtra." "They prefer tables over charts." Stored as structured facts or embedded notes, retrieved by relevance.

## Procedural memory

How to do things: instructions, playbooks and examples that improve over time. In practice, this is often your prompts, skills and tool descriptions.

## Design questions

- **What's worth remembering?** Extract durable, useful facts. Drop noise.
- **When to recall?** Retrieve by relevance to the current request, not everything at once.
- **When to forget?** Facts go stale. Add timestamps and let newer facts override older ones.
- **Who controls it?** Users should be able to see and delete what's stored.
- **Who can see it?** Memory is per user or per tenant. Never across.

## My advice

Start with good working memory (context management) and a small, explicit semantic memory. Add episodic memory only when you have a use for it. More memory isn't better; relevant memory is.
