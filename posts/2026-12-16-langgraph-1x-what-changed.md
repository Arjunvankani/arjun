---
title: "LangGraph in late 2026: what changed since 1.0, and what I use"
date: 2026-12-16
tags: [langgraph, agentic-ai, news]
summary: "A year after LangGraph's stable 1.0 release, here are the changes that matter for production agents."
---

LangGraph reached its stable 1.0 release in October 2025, with a promise of no breaking changes until 2.0. Since then, the 1.x line has kept moving: 1.1 in March 2026, 1.2 in May, and frequent point releases through the autumn.

Here's what I think matters if you run agents in production.

## Stability first

The most important "feature" of 1.0 was the stability promise. Before it, upgrading meant rewriting. Now I can upgrade point releases routinely, which matters more for a production system than any single new capability.

## Features worth knowing

Release notes and coverage of the 1.x line highlight a few themes:

- **Durable execution and checkpointing** keep improving, including better handling of subgraph checkpoints.
- **Streaming** has new, more structured event formats, which make it easier to render progress in a UI.
- **Approvals and interrupts** for human-in-the-loop steps.
- **Node timeouts**, so one slow step can't hang a whole graph.
- **MCP integration**, so graphs can use tools from MCP servers directly.
- **Prompt caching improvements** for Anthropic models.

## What I actually use

1. **Checkpointing on Postgres**, so a conversation or long task can resume after a failure.
2. **Interrupts** before any step with side effects, so a human approves.
3. **Typed state** with only what each node needs.
4. **Timeouts and step limits** on every loop.
5. **Streaming events** to show progress in the UI.

## My advice

If you're on an older pre-1.0 version, the upgrade is worth it for the stability promise alone. If you're starting fresh, start on the current 1.x and design around checkpoints and interrupts from day one. They're what separate a demo graph from a production one.

Source: [LangChain changelog](https://docs.langchain.com/oss/python/releases/changelog/index.html)
