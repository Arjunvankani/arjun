---
title: "Evals before demos: a forward-deployed playbook for shipping AI agents"
date: 2026-12-16
tags: [evals, forward-deployed, career]
summary: "AI pilots don't die in the demo. They die the week after, on real data. Here's the loop I use to take an agent from prototype to something a customer relies on."
---

Every AI agent looks great in a demo. The demo uses the questions you picked, on the data you cleaned, in the order you rehearsed. The real test comes the week after, when actual users ask actual questions on messy data.

That gap between "impressive demo" and "thing people depend on" is exactly why forward-deployed engineering has become one of the most in-demand roles in AI. Here's the loop I use to close it.

## Step 1: Sit with the user before writing a prompt

Collect 30–50 real questions, the way users phrase them, before building anything. Not "what would you like the agent to do?" but "show me what you asked last week." These become your first eval set, and they will look nothing like the questions you would have invented.

## Step 2: Write the eval before the agent

For each question, write down what a good answer must contain and what it must never contain. Some checks are exact (the right number, the right SQL table). Some need an LLM-as-judge with a tight rubric. Some are behavioural: *did it ask for clarification when the question was ambiguous?*

Now "is the agent good?" has an answer that's a number, not a vibe.

## Step 3: Build the smallest thing that passes

Start with one model, one prompt, one tool. Run the evals. Only add complexity — a router, a second agent, re-ranking, fine-tuning — when a specific group of failing cases demands it. Most agents I've seen are over-engineered for cases nobody has tested.

## Step 4: Ship with guardrails and tracing

Before real users touch it: input and output guardrails, structured logging of every step (route chosen, documents retrieved, tool calls, latency, cost), and a thumbs-up / thumbs-down in the UI. Tracing is what turns a user's "it gave a weird answer" into a reproducible test case.

## Step 5: Turn every failure into a test

This is the loop that compounds. Every bad answer from production gets triaged into: retrieval missed, wrong route, bad tool parameters, or model reasoning. Then it joins the eval set. After a few weeks the eval set reflects reality far better than anything you could have designed up front.

## Why this matters for the job

When I look at what companies hiring AI engineers ask for now, the pattern is consistent: agents, evals, RAG, tool use, and the ability to deploy into messy real-world systems. Model knowledge is table stakes. The rare skill is taking an agent from "works on my laptop" to "works for the customer" — and being able to prove it with numbers.

Demos get meetings. Evals get production.
