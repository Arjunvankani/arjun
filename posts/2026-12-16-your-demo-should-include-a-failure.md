---
title: "Hot take: your AI demo should include a failure"
date: 2026-12-16
tags: [hot-take, forward-deployed]
summary: "A perfect demo sets expectations you can't meet. Showing how the system fails builds more trust than hiding it."
---

Every AI demo I've seen goes the same way: carefully chosen questions, perfect answers, applause. Then real users arrive with real questions, and trust collapses.

I think demos should include a failure. On purpose.

## Why

**It sets honest expectations.** Every AI system makes mistakes. If the demo implies it doesn't, the first mistake in production feels like a betrayal.

**It shows the safety design.** The interesting part of a production AI system isn't the happy path. It's what happens when it's unsure: does it ask a clarifying question? Say "I don't know"? Block a risky request? That's what decision-makers should see.

**It builds credibility.** When you show a failure and explain how it's caught, the audience believes your success cases more.

## What to show

- An ambiguous question, and the system asking for clarification.
- A question outside its knowledge, and the system declining to guess.
- A malicious or risky request, and the guardrail stopping it.
- A real mistake, and how it's logged and fixed.

## The objection

"Won't it make the product look weak?" In my experience, no. It makes the product look *engineered*. Anyone who has worked with AI knows it isn't perfect. Showing that you know too, and designed for it, is what separates a prototype from a product.

The homepage of this site does exactly this: try asking it to drop a database table.
