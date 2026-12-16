---
title: "Keeping agent costs predictable with token budgets"
date: 2026-12-16
tags: [production, agentic-ai]
summary: "Agents can spend money in loops. Budgets per request, per step and per user keep the bill boring."
---

A chatbot's cost per request is roughly predictable. An agent's isn't. It can call tools, read results, think, and call more tools. One confused agent can cost as much as a hundred normal requests.

Here's how I keep costs boring.

## Budget at three levels

1. **Per step.** Cap the size of what goes into each model call. Truncate long tool outputs, summarise long histories.
2. **Per request.** A maximum number of steps and a maximum total tokens. When reached, the agent stops and returns its best answer with a note.
3. **Per user or tenant.** Daily limits, so one heavy user or a bug can't consume everyone's budget.

## Track it everywhere

Every model call logs input tokens, output tokens, model name and which agent and step made it. With that, you can answer questions like "which agent is most expensive?" and "did yesterday's prompt change double our cost?"

## Cheap wins

- **Right model per job.** Routing and classification rarely need the biggest model.
- **Trim context.** Most prompts carry history and documents that don't help the current step.
- **Cache** repeated, stable answers like documentation lookups.
- **Stop early.** If the answer is found in step two, don't continue to step five.

## Make it visible

A simple dashboard of cost per day, per agent and per user turns cost from a monthly surprise into a daily number someone owns.

Cost control isn't glamorous, but it's often the difference between an AI feature that survives the finance review and one that gets switched off.
