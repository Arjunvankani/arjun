---
title: "Reasoning models: when thinking longer is worth paying for"
date: 2026-12-16
tags: [llm, gpt, claude]
summary: "Models that spend extra tokens thinking before answering are stronger on hard problems and wasteful on easy ones."
---

Most major model families now offer some form of extended reasoning: the model works through a problem step by step, internally, before giving its answer. GPT, Claude and Gemini models all have versions or settings for this. It's powerful, and it's easy to overuse.

## What you get

Extended reasoning helps most on tasks where a person would also need to think:

- Multi-step maths and logic.
- Complex code changes and debugging.
- Planning, like breaking a task into steps for an agent.
- Analysing a long document to answer a subtle question.
- Choosing between options with trade-offs.

## What you pay

- **Latency:** thinking takes time, sometimes many seconds.
- **Cost:** reasoning tokens are usually billed.
- **Overthinking:** on easy tasks, extra reasoning adds nothing and can occasionally talk the model out of a correct simple answer.

## How I use it in agents

- **Router and classifiers:** no extended reasoning. They need to be fast and cheap.
- **Planning steps:** yes, a moderate budget.
- **Simple tool calls and formatting:** no.
- **Hard analysis or code generation:** yes, with a cap.

Most APIs let you set a thinking budget or effort level. Treat it like any other parameter: tune it per step, and measure quality against cost.

## The test

Run your eval set with reasoning off, low and high. If the scores barely change, you're paying for nothing. If one category of questions jumps, enable reasoning just for that route.

Thinking is a resource. Spend it where the problem is hard.
