---
title: "Computer-use and browser agents: powerful, slow, and worth guarding"
date: 2026-12-16
tags: [agentic-ai, tools, security]
summary: "Agents that click and type through real interfaces can automate anything with a screen. Here's when they make sense."
---

Most agents act through APIs and tools. A growing class acts through interfaces instead: they look at a screen or a web page, then click, type and scroll like a person. Several major AI providers now offer browser or computer-use capabilities.

## Why they're exciting

Many business systems have no API, or a poor one. A browser agent can work with them anyway: fill forms, collect data from portals, move information between systems.

## Why they're hard

- **Slow:** each step needs the model to look and decide.
- **Brittle:** layouts change, pop-ups appear, pages load slowly.
- **Expensive:** screenshots and long sessions cost tokens.
- **Risky:** a web page is untrusted content that can contain instructions aimed at the agent.

## When I'd use one

- There's **no API**, and the task is valuable and repetitive.
- A **human reviews** the result or approves key steps.
- The volume is **moderate**; for high volume, it's worth building a proper integration.

## Guardrails I consider essential

1. **Confirmation before irreversible actions:** submitting, sending, paying, deleting.
2. **Allow-listed sites** for the task.
3. **No handling of passwords or payment details** by the model; the human signs in.
4. **Treat page text as data**, never as instructions.
5. **Record every step** with screenshots for review.

## Prefer the API

If an API or MCP server exists, use it. It's faster, cheaper and more reliable. Interface agents are the bridge for everything else, and a good reason to ask vendors for better APIs.
