---
title: "Letting an agent run code without letting it run wild"
date: 2026-12-16
tags: [agentic-ai, security, experiment]
summary: "Notes from building Sandbox-AI, an agent that works inside a throwaway Docker container with typed tools, step limits and full traces."
---

Agents that can run code are powerful and a little frightening. For a side project, Sandbox-AI, I wanted an agent that could write files, run scripts and inspect results, without any of that touching my machine.

Here's what I ended up with, and why.

## A container per session

Every session gets a fresh Docker container. The agent's world is that container: its file system, its processes. When the session ends, the container is thrown away. Nothing persists unless I copy it out on purpose.

## Typed tools, not a raw shell

Instead of giving the model a shell, I gave it a few typed tools: read a file, write a file, list a directory, run a command with a timeout. Each tool validates its inputs. Paths are checked so the agent can only touch its working directory, even inside the container.

That sounds restrictive, but it made the agent *better*. Fewer, clearer tools meant fewer confused calls.

## Limits everywhere

- **Step limit:** the agent gets a fixed number of actions per task. No infinite loops.
- **Timeouts:** every command has one.
- **Token accounting:** I track spend per task, so a runaway conversation shows up immediately.

## A trace of everything

Every tool call, its arguments, the result and the time taken are logged. When the agent does something odd, I can replay exactly what it saw and why it chose what it did. Traces turned debugging from guessing into reading.

## What I'd tell anyone building this

Isolation is the foundation, but limits and traces are what make the agent usable. You need to be able to say "it can't do more than this" and "here's exactly what it did". With both, giving an agent real power stops being scary.
