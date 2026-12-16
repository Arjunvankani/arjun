---
title: "Tracing every agent step is how I debug in production"
date: 2026-12-16
tags: [observability, production, agentic-ai]
summary: "When a multi-agent system gives a wrong answer, you need to replay exactly what each step saw and decided."
---

"The AI gave a weird answer" is the most common bug report I get. Without traces, it's nearly impossible to investigate. With them, it usually takes minutes.

## What I record for every request

- The user's input and a request ID.
- The router's decision, with its reason.
- Every model call: prompt (or a reference to it), model, parameters, output, tokens, latency.
- Every tool call: arguments, result (truncated if large), errors, latency.
- Guardrail checks: which ran, what they decided.
- The final output shown to the user.

All linked by the request ID, so one view shows the whole story.

## How I use traces

**Debugging.** Find the step where things went wrong. Usually it's retrieval returning the wrong passages, a tool error the agent misread, or a misrouted question.

**Building evals.** Bad traces become new golden test cases. Every production bug should become a regression test.

**Cost and latency.** Traces show which steps are slow or expensive, so you optimise the right thing.

**Explaining to users.** When a user asks "why did it say that?", the trace has the answer.

## Privacy

Traces contain user data. They need access control, retention limits and redaction of sensitive fields, like any other production log.

## Start on day one

Adding tracing after launch means the first weeks of the most interesting failures are lost. It's one of the first things I set up on any agent project.
