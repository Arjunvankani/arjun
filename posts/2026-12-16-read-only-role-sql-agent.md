---
title: "The single most important line in my SQL agent is a database role"
date: 2026-12-16
tags: [sql-agent, guardrails, security]
summary: "Prompts can be talked around. A read-only database user can't. Put your hardest guardrail where the model can't reach it."
---

People ask how we stop a text-to-SQL agent from deleting data. The honest answer isn't a clever prompt. It's a database user that physically cannot write.

## Prompts are suggestions

You can tell a model "only write SELECT statements", and it will, almost always. But "almost always" is not a security property. A clever prompt injection, an odd edge case, or a model update can produce something you didn't expect. If the only thing between that output and your production data is the model's good behavior, you don't have a guardrail.

## Defence in layers

Here's the stack I use, from outermost to innermost:

1. **Input checks.** Obvious injection attempts ("ignore your instructions", "drop table") are stopped before the model sees them.
2. **Query parsing.** The generated SQL must parse as exactly one `SELECT`. Anything else is rejected.
3. **Allow-list.** Every table and column referenced must be on the list of approved reporting views.
4. **Limits.** A row limit and statement timeout are enforced.
5. **The role.** The connection uses a database user with `SELECT` on those views and nothing else.

Layers 1 to 4 catch nearly everything and give good error messages. Layer 5 is the one that holds when the others fail.

## Same idea everywhere

This isn't just about SQL. Any agent with tools should have its hardest limits enforced **outside** the model: API keys scoped to read-only, file access restricted to one directory, spending caps set at the provider. Assume the model will eventually do something surprising, and make sure the surprise can't be expensive.

Put your hardest guardrail where the model can't reach it.
