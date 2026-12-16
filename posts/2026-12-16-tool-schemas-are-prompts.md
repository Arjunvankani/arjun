---
title: "Your tool schemas are prompts too"
date: 2026-12-16
tags: [agentic-ai, tools, prompt-engineering]
summary: "When an agent calls the wrong tool or passes bad arguments, the fix is usually in the tool's name and description, not the system prompt."
---

When people debug tool-calling agents, they stare at the system prompt. But the model reads something else just as carefully: the name, description and parameters of every tool you give it.

That's a prompt. Write it like one.

## Common mistakes

- **Vague names.** `process_data`, `handle_request`, `run`. The model has to guess what they do.
- **Overlapping tools.** `get_campaign`, `fetch_campaign_details`, `campaign_lookup`. If you can't explain the difference in one sentence, the model can't either.
- **Missing constraints.** A `date` parameter with no format. A `limit` with no maximum. An `id` with no hint about where IDs come from.
- **No guidance on when *not* to use it.**

## What a good tool description includes

1. **What it does**, in one plain sentence.
2. **When to use it**, and when to use a different tool instead.
3. **Parameter formats and examples.** "`start_date`: YYYY-MM-DD, in IST. Example: 2026-11-01."
4. **What it returns**, so the model knows what to do next.
5. **Side effects.** "This creates a draft. It does not publish."

## Make errors teach

When a tool call fails, return an error message the model can act on: "`campaign_id` 123 not found. Use `search_campaigns` to find IDs by name." A good error turns a dead end into a second attempt that works.

## Fewer, sharper tools

I'd rather give an agent five well-described tools than fifteen overlapping ones. Every extra tool is another option the model can pick wrongly.

Next time your agent misuses a tool, read the tool's description out loud as if you'd never seen the code. You'll usually find the bug.
