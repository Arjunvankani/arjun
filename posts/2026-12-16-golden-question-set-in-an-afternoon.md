---
title: "Build a golden question set in one afternoon"
date: 2026-12-16
tags: [evals, production]
summary: "You don't need a research team to evaluate an LLM feature. Thirty real questions with known answers will catch most regressions."
---

"We should set up evals" is said in a lot of meetings and done in very few. It sounds like a big project. It doesn't have to be.

Here's how I build a first golden set in an afternoon.

## Step 1: Collect real questions (1 hour)

Pull 50 to 100 actual user messages from logs, support tickets or the demo sessions. Not ones you made up; real ones, with typos and vague wording. Pick 30 that cover the common cases and a few known-hard ones.

## Step 2: Write the expected answer (2 hours)

For each question, write down what a correct answer must contain. Not the exact wording, but the checkable facts:

- For a SQL agent: the correct number, or the correct query result.
- For RAG: which document should be cited, and the key fact.
- For a router: which agent should handle it.

If you can't decide what's correct, that's a finding too. Your product's definition is unclear.

## Step 3: Make it runnable (1 hour)

A simple script: run each question through the system, compare against expectations, print a score and the failures. Exact match where possible, a few keyword checks where not, and an LLM judge only for the fuzzy cases.

## Step 4: Run it on every change

Prompt edit? Run it. Model upgrade? Run it. New schema description? Run it. Put it in CI if you can.

## What you get

Not a research benchmark. A smoke alarm. The first time it catches a prompt tweak that broke a third of the SQL questions, it will have paid for the afternoon many times over.

Start with 30. Add every bug you find in production. In three months you'll have the most valuable test suite in the project.
