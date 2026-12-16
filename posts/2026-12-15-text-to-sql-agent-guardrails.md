---
title: "Text-to-SQL agents business users can actually trust"
date: 2026-12-15
tags: [sql-agent, guardrails, production]
summary: "Turning natural language into SQL is easy to demo and hard to trust. These are the guardrails that made a SQL agent safe enough for non-technical users."
---

Ask any LLM to write SQL and it will. The trouble starts when a marketing manager types "how many customers did we lose last month" and gets a confident number that is quietly wrong. Nobody checks the query. They paste the number into a slide.

I built a SQL agent so business users could ask questions about campaign and customer data without knowing SQL. These are the guardrails that mattered most.

## Guardrail 1: Read-only, at the database level

Don't rely on the prompt for this. The agent connects with a database role that can only `SELECT`, on an allow-listed set of views. A prompt-injection that asks for `DROP TABLE` fails at the permission layer, not in the model's good judgement.

## Guardrail 2: A curated schema, not the whole database

Dumping 200 tables into the context window makes the model worse, not better. The agent sees a curated semantic layer: a handful of business-friendly views with column descriptions written in the users' own vocabulary ("churned" means X, "active campaign" means Y). Most "wrong answer" bugs were really "ambiguous definition" bugs.

## Guardrail 3: Validate before you execute

Every generated query goes through checks before it runs:

1. parse it (reject anything that isn't a single `SELECT`),
2. check every table and column against the allow-list,
3. force a `LIMIT` and a timeout,
4. run `EXPLAIN` to catch accidental full scans of large tables.

If a check fails, the error goes back to the model for one repair attempt. If the repair fails too, the user gets an honest "I couldn't answer that" — never a guess.

## Guardrail 4: Show your work

The answer always comes with a plain-English restatement of what was computed: *"Customers whose last purchase was between 1 and 30 November, compared with October."* Users catch misunderstandings in that sentence far faster than they would in SQL.

## Guardrail 5: A golden question set

I keep a set of real questions with known-correct answers. Any change to the prompt, schema descriptions or model runs against it. It's the cheapest insurance I know: a regression shows up in CI instead of in someone's quarterly review.

## What I'd tell anyone building one

Accuracy on a benchmark is not the goal. **Trust** is the goal, and trust comes from the boring parts: permissions, validation, transparency and regression tests. The model writing SQL is the easy 20%.
