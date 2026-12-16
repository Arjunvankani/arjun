---
title: "MCP security: the five risks I check before connecting a server"
date: 2026-12-16
tags: [mcp, security, guardrails]
summary: "Connecting an MCP server gives a model new powers. These are the questions I ask before trusting one."
---

Every MCP server you connect gives your agent new abilities. That's the point, and also the risk. Before connecting one, I go through five checks.

## 1. Who wrote it?

An MCP server is code that runs with access to your data. Treat it like any dependency: is it from the vendor, a trusted maintainer, or a random repository? Read the code or prefer official servers and registries.

## 2. What can it do?

List the tools. Are any of them writes, deletes, sends or payments? If so, does your host ask for confirmation before those run? Read-only servers are low risk; write-capable servers need guardrails.

## 3. What credentials does it hold?

The server should use the narrowest token possible, scoped to one user and the minimum permissions. An admin key inside an MCP server is a single prompt injection away from disaster.

## 4. Can content it returns inject instructions?

If a tool returns emails, web pages, tickets or documents, that content can contain text aimed at the model. The host should treat tool results as data, and the agent shouldn't follow instructions found inside them.

## 5. Can it leak data across tools?

An agent with a "read private docs" tool and a "send email" tool can be tricked into combining them. Think about which tool combinations would be dangerous, and require confirmation for anything that sends data out.

## The principle

MCP standardised the plug. It didn't make every appliance safe. The protocol has added authorization hardening over time, but the responsibility for what you connect, and with which permissions, stays with you.

Connect deliberately, start read-only, and confirm side effects. That covers most of the risk.
