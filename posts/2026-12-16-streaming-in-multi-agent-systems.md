---
title: "Streaming responses when several agents are involved"
date: 2026-12-16
tags: [production, ux, architecture]
summary: "Streaming one model's output is easy. Streaming a multi-agent pipeline means deciding what the user should see while work happens."
---

Streaming tokens from a single model makes a chatbot feel fast. In a multi-agent system, the first agent might be routing, the second querying a database, the third writing the answer. What do you stream while that happens?

## Stream progress, then the answer

Users don't need to see the router's internal output. They need to know something is happening. I stream short status events first:

- "Understanding your question…"
- "Querying campaign data…"
- "Writing the answer…"

Then the final agent's text streams normally.

## Use a structured event stream

Instead of raw text, the backend sends typed events: `status`, `token`, `table`, `error`, `done`. The frontend renders each appropriately. A `table` event becomes a real table, not markdown that arrives one character at a time.

## Don't stream things that might be retracted

If an output will be checked by a guardrail after it's generated, don't stream it straight to the user. Stream status, run the check, then show the result. Showing text and then deleting it destroys trust.

## Handle cancellation

Users stop waiting and ask something else. When a request is cancelled, stop the downstream calls too. Otherwise you pay for answers nobody sees.

## Measure time to first meaningful event

Not just time to first token. The metric that matches user experience is how long until they see something that tells them the system understood and is working.

Streaming is a UX feature as much as a technical one. Design what the user sees, not just how bytes move.
