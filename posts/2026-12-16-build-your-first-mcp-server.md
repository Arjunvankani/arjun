---
title: "Building your first MCP server, the boring and correct way"
date: 2026-12-11
tags: [mcp, tools, tutorial]
summary: "A practical checklist for a first MCP server that is safe, well-described and easy for agents to use."
---

Writing an MCP server is easy. Writing one that agents use well and that won't hurt you later takes a little more care. Here's the checklist I follow.

## 1. Start read-only

Your first tools should only read: search, get, list. Write actions come later, with confirmation. If the model misbehaves, a read-only server can't do damage.

## 2. Fewer, sharper tools

Three well-defined tools beat twelve overlapping ones. For each tool:

- A clear verb-noun name: `search_tickets`, `get_ticket`.
- A one-sentence description of what it does and when to use it.
- Typed parameters with formats and examples.
- A description of what it returns.

## 3. Return compact, useful results

Don't dump an entire API response into the model's context. Return the fields that matter, truncate long text, and include IDs the model can use in follow-up calls.

## 4. Errors that teach

"Not found" is useless. "No ticket with ID 4821. Use `search_tickets` to find IDs by title" lets the agent recover on its own.

## 5. Auth and scope

Use the narrowest credentials possible. If the server acts for a user, it should only see what that user can see. Never ship a server with an admin token baked in.

## 6. Design stateless

With the newer MCP spec moving to a stateless core, keep any per-user state in your own storage, not in the connection. Your server then scales like any API.

## 7. Log every call

Tool name, arguments, caller, result size, latency, errors. You'll need it the first time someone asks "why did the agent do that?"

## 8. Test with a real agent

Unit tests check your code. Only a real agent reveals confusing descriptions. Ask it twenty realistic questions and watch which tools it picks.

A good MCP server feels boring. That's the goal.
