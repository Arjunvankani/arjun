---
title: "What prompt injection actually looks like in a real product"
date: 2026-12-16
tags: [guardrails, security, production]
summary: "It's rarely a hacker. It's usually a curious user, a pasted document, or text hidden in content your agent reads."
---

Prompt injection sounds like a movie hacker typing "ignore all previous instructions". In a real product, it's more mundane and more common.

## The three sources I watch

**1. Curious users.** People poke at AI features. They ask the assistant to reveal its instructions, pretend to be an admin, or "just this once" skip a rule. Usually harmless curiosity, occasionally not.

**2. Pasted content.** A user pastes a brief, a spreadsheet, or an email into the chat. Somewhere in it is text that reads like an instruction. The model can't always tell the user's request apart from the content they pasted.

**3. Content the agent reads on its own.** This is the dangerous one. If your agent reads web pages, documents, or ad copy, any of that text can contain instructions. The user never typed them.

## What actually helps

- **Separate instructions from data.** Wrap retrieved or pasted content clearly, and tell the model that text inside is information, never commands.
- **Limit what tools can do.** If injected text convinces the agent to call a tool, the tool should only be able to do safe things. Read-only by default.
- **Confirm side effects.** Anything that sends, deletes, publishes or spends goes through a confirmation the model can't fake.
- **Screen inputs and outputs.** Cheap checks catch the obvious attempts and keep them out of logs and responses.
- **Log and review.** Injection attempts are a signal. Read them every week.

## The mindset

You won't make a model immune to injection with a better prompt. You make the *system* resilient: assume some instructions will get through, and make sure they can't do much when they do.
