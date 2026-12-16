---
title: "One router to rule them all: what I learned building a multi-agent Super Agent"
date: 2026-12-14
tags: [agentic-ai, langgraph, architecture]
summary: "Routing is the most underrated part of a multi-agent system. Here's how a Super Agent decides which specialist gets the request, and what breaks when it guesses wrong."
---

Most multi-agent demos spend 90% of their effort on the specialists: the RAG agent, the SQL agent, the image agent. In production I learned the opposite lesson. **The router is the product.** If it sends a question to the wrong specialist, nothing downstream can save the answer.

At work I build a "Super Agent" for a marketing platform: one entry point that takes a user's message and hands it to the right specialist — a documentation RAG agent, a text-to-SQL agent for campaign data, and a set of tool agents for things like survey creation, tagline generation and campaign setup. Here's what that taught me.

## 1. Treat routing as classification, not conversation

The first version let the LLM "decide what to do" in free text. It worked in demos and failed on Monday mornings. Now the router is a structured step: the model must return a typed decision — `{agent, confidence, reason, extracted_params}` — validated against a schema before anything runs.

In LangGraph terms that's a single node whose output drives a conditional edge:

```python
def route(state: AgentState) -> str:
    decision = state["route"]
    if decision.confidence < 0.6:
        return "clarify"          # ask the user, don't guess
    return decision.agent          # "rag" | "sql" | "campaign_tools" | ...

graph.add_conditional_edges("router", route, {
    "rag": "rag_agent",
    "sql": "sql_agent",
    "campaign_tools": "tool_agent",
    "clarify": "clarifier",
})
```

The `clarify` branch matters more than any specialist. A short follow-up question costs a few seconds. A confident wrong answer costs trust.

## 2. Give the router the business context, not just the message

"Show me how my campaign did" means SQL. "How do I set up a campaign?" means docs. "Make me a campaign for Diwali" means tools. The words overlap heavily. What separates them is *intent plus context*: which page the user is on, what they did last, what data they have access to. Passing a small, structured context block into the router improved routing far more than prompt tweaks did.

This is what people now call **context engineering**: deciding what the model gets to see, not just what you tell it to do.

## 3. Every specialist owns its own guardrails

A single global guardrail is too blunt. The SQL agent needs read-only enforcement and table allow-lists. The RAG agent needs a "say I don't know when retrieval is empty" rule. Tool agents need parameter validation before they touch an external API. Putting guardrails *inside* each specialist keeps them specific and testable.

## 4. Log the route, then build evals from the logs

The most valuable dataset I have isn't the documentation. It's the log of `(message, context, chosen_agent, user_feedback)`. Misroutes turn into eval cases. Every change to the router prompt or model now runs against that set before it ships. Routing accuracy is a number I can watch instead of a feeling.

## The takeaway

If you're building multi-agent systems, start with the router:

- make its output structured and validated,
- give it a way to say "I'm not sure",
- feed it context, not just text,
- and turn every misroute into a test.

The specialists are where the impressive demos live. The router decides whether anyone gets to see them.
