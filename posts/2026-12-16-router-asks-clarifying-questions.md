---
title: "Why my router agent is allowed to say “which one did you mean?”"
date: 2026-12-16
tags: [agentic-ai, architecture, ux]
summary: "A router that always picks an agent looks confident and is often wrong. Letting it ask one short question was the cheapest accuracy fix I've made."
---

The first version of our Super Agent's router had one job: read the user's message and hand it to the right specialist. SQL agent for numbers, RAG agent for "how do I", tool agents for "make me something". It always picked one, because that's what a classifier does.

The problem showed up in the logs, not in the demo. Messages like "show me the Diwali campaign" are genuinely ambiguous. Do they want the performance numbers? The creative? The setup instructions? The router guessed, and a wrong guess cost far more than a question would have. The user got a confident table when they wanted a preview, assumed the product didn't understand them, and left.

## The fix: a fourth option

Now the router has four outputs, not three: route to one of the agents, or **clarify**. Clarify fires when the top two candidates are close, or when no agent clearly fits. The question is short and offers real choices:

> Do you want this campaign's numbers, its creatives, or help editing it?

That's it. One question, three buttons. The user's answer goes straight to the right agent with the original message attached.

## What makes a good clarifying question

- **It offers options**, not an open "what do you mean?". Users answer choices fast; they abandon open questions.
- **It asks once.** If the second turn is still unclear, pick the most likely route and say what you assumed.
- **It's logged.** Every clarify is a labelled example of ambiguity, and those examples are the best training data for improving the router later.

## Why this matters more than a better model

You can spend weeks tuning a router prompt to squeeze out a few points of accuracy. Or you can accept that some inputs are ambiguous *for humans too*, and design for it. A good human assistant asks. An agent that never asks isn't smarter; it's just guessing quietly.

The rule I follow now: a question costs a few seconds, a wrong answer costs trust. Spend the seconds.
