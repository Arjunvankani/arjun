---
title: "Hot take: most 'agents' should be workflows"
date: 2026-12-16
tags: [hot-take, agentic-ai, architecture]
summary: "If you can draw the steps on a whiteboard, you probably don't need the model to decide them at runtime."
---

I build agents for a living, so take this seriously: **a lot of what gets called an agent should be a workflow.**

An agent, in the strict sense, lets the model decide what to do next: which tool, in which order, when to stop. A workflow has fixed steps, and the model fills in the parts that need language: classify this, extract that, write this paragraph.

## Why workflows win more often than people admit

- **They're predictable.** Same input, same path. You can test them like normal software.
- **They're cheaper.** No reasoning tokens spent deciding what's obvious.
- **They fail loudly.** When step 3 breaks, you know it was step 3.
- **Stakeholders understand them.** You can show a business owner the flowchart and they can tell you what's wrong with it.

## When you actually need an agent

Agents earn their cost when the path genuinely depends on what's discovered along the way: debugging, open research, multi-step data exploration where each query depends on the last result. If the number of possible paths is small and known, write them down.

## The pattern I use

Most of my production systems are **workflows with agentic pockets**. A fixed graph routes the request, applies guardrails, and formats the output. Inside one or two nodes, a model has freedom to call tools in a loop, with a step limit.

That's not less ambitious. It's what makes the ambitious part safe to ship.

The test I use: if I can draw the steps on a whiteboard in five minutes, it's a workflow. Build it as one, and save the agent for the part you can't draw.
