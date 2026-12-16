---
title: "MCP explained in five minutes for engineers who build agents"
date: 2026-12-16
tags: [mcp, agentic-ai, tools]
summary: "What the Model Context Protocol is, what servers expose, and why it replaced one-off tool integrations."
---

Before MCP, every AI app wrote its own integration for every tool: one connector for GitHub in app A, another for app B, another for app C. The Model Context Protocol is the fix: **one open standard for connecting models to tools and data.**

## The pieces

- **Host:** the AI application the user talks to (a chat app, an IDE, your own agent).
- **Client:** the part of the host that speaks MCP to a server.
- **Server:** a small program that exposes capabilities from a system, like a database, a file system, or a SaaS product.

## What a server exposes

1. **Tools:** actions the model can call, with typed inputs. "Search issues", "run query", "create draft".
2. **Resources:** data the app can read and put in context, like files or records.
3. **Prompts:** reusable templates a user can pick.

Write an MCP server once, and any MCP-compatible host can use it.

## Why it took off

- **Write once, use everywhere.** Tool builders stopped maintaining a different plugin for each AI app.
- **Vendor neutral.** MCP was donated to the Agentic AI Foundation under the Linux Foundation in December 2025, and the major model vendors support it.
- **It matches how agents work.** Agents need tools; MCP is a clean, typed way to give them tools.

## What it doesn't solve

MCP standardises the connection. It doesn't make tools safe or agents smart. You still need scoped permissions, confirmation for risky actions, and good tool descriptions. A badly described tool is just as confusing over MCP as anywhere else.

## Where to start

Pick one internal system your team queries constantly, wrap its three most useful read-only operations as an MCP server, and connect it to the assistant you already use. It's an afternoon of work, and it's the clearest way to understand why MCP matters.
