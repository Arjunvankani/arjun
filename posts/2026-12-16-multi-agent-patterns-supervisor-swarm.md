---
title: "Multi-agent patterns: supervisor, hierarchy, or handoffs?"
date: 2026-12-16
tags: [agentic-ai, architecture, langgraph]
summary: "Three common ways to organise several agents, and how I choose between them."
---

Once a single agent has too many tools or too many responsibilities, splitting it into several specialised agents helps. The question is how they coordinate. Three patterns cover most systems.

## 1. Supervisor (router)

One coordinator decides which specialist handles each request, and the specialist returns its result.

- **Good for:** clear categories of work, like data questions, documentation questions and content creation.
- **Pros:** easy to understand, test and monitor. One place to add guardrails.
- **Cons:** the supervisor can become a bottleneck, and misrouting is the main failure.

This is the pattern behind our Super Agent at work, with a clarify option when routing is uncertain.

## 2. Hierarchy

Supervisors of supervisors. A top-level agent delegates to team leads, each with their own specialists.

- **Good for:** large systems with many domains.
- **Pros:** each level has a small, focused set of choices.
- **Cons:** more hops, more latency, more places to debug.

## 3. Handoffs (swarm)

Agents pass control directly to each other: the support agent hands off to the billing agent, which hands back when done.

- **Good for:** conversations that move naturally between topics.
- **Pros:** flexible and natural.
- **Cons:** harder to predict and test, and easy to create loops.

## How I choose

- Start with **one agent** and good tools.
- When it struggles, move to a **supervisor** with two or three specialists.
- Only add hierarchy or handoffs when you have evidence the simpler shape isn't enough.

Whatever the pattern: limit steps, trace every handoff, and evaluate routing as its own metric. Most multi-agent bugs are coordination bugs, not model bugs.
