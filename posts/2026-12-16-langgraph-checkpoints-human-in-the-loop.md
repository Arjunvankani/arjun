---
title: "LangGraph checkpoints and interrupts: pausing an agent for a human"
date: 2026-12-16
tags: [langgraph, agentic-ai, guardrails]
summary: "How to stop an agent before a risky step, wait for a person, and resume exactly where it left off."
---

The most useful production feature in LangGraph, for me, isn't a model integration. It's the ability to **pause a graph, wait for a human, and resume** without losing anything.

## Checkpoints

A checkpointer saves the graph's state after each step: the messages, the variables, which node runs next. Store it in Postgres and you get:

- **Resumable conversations** keyed by a thread ID.
- **Recovery** after a crash or deploy.
- **Time travel** for debugging: inspect the state at any earlier step.

## Interrupts

An interrupt stops the graph at a chosen point and returns control to your application. Typical uses:

- **Approve before acting:** the agent drafted an email or a database change; a human approves, edits or rejects.
- **Ask for missing information:** the agent needs a value only the user knows.
- **Review sensitive output** before it's shown.

When the human responds, you resume the same thread with their input, and the graph continues from the saved checkpoint.

## A pattern I use

1. The agent plans and prepares the action.
2. An interrupt shows the user exactly what will happen: "Create this campaign with these settings?"
3. The user approves or edits.
4. The graph resumes and executes only the approved action.
5. The result and the approval are logged.

## Why it matters

Agents that can act need a way to ask permission that the model can't skip. Because the interrupt lives in the graph, not in the prompt, the model can't talk its way past it.

This is how you give agents real tools without giving them unchecked power.
