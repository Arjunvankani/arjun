---
title: "Function calling in GPT and Claude: same idea, different details"
date: 2026-12-16
tags: [gpt, claude, tools]
summary: "Both model families let you define tools with JSON schemas. The patterns that make tools reliable are the same for both."
---

OpenAI's GPT models and Anthropic's Claude models both support tool use, often called function calling. If you build agents that may switch providers, it helps to see what's shared and what differs.

## What's the same

- You describe each tool with a **name, a description and a JSON schema** for its inputs.
- The model decides whether to call a tool and returns a structured **tool call** with arguments.
- Your code **executes the tool** and sends the result back.
- The model continues, possibly calling more tools, until it answers.

The model never runs your code. It asks; you execute.

## What differs

The exact message formats, field names, how tool results are sent back, how parallel tool calls are represented, and options for forcing or disabling tool use all differ between providers' APIs. Check each provider's current docs rather than relying on memory; these details change.

## How I stay portable

1. **Define tools once** in my own format and convert to each provider's format in a thin adapter layer.
2. **Validate arguments** with my own schema checks, regardless of provider.
3. **Keep tool descriptions provider-neutral.** Good descriptions help every model.
4. **Run the same eval set** on both. Models differ in when they choose to call tools, and only tests show it.
5. **Consider MCP** for tools shared across applications. Both ecosystems support it.

## What actually decides reliability

Not the provider. It's the quality of tool names and descriptions, the number of tools, clear error messages, and validation. Those habits carry over to whichever model you use next.
