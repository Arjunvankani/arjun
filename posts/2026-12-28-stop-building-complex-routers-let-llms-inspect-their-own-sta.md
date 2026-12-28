---
title: "Stop Building Complex Routers: Let LLMs Inspect Their Own State"
date: 2026-12-28
tags: [langgraph, agents, architecture]
summary: "Static intent classification routers fail in production multi-agent systems; dynamic state inspection lets agents route themselves reliably."
---

If you are building a multi-agent system with LangGraph and your first node is a rigid intent classifier mapping user input to a fixed set of downstream agents, you are fighting your own architecture. 

Most production routing setups rely on a specialized LLM call or a embedding-distance lookup to decide whether an incoming message goes to a RAG agent, a text-to-SQL agent, or a suite of tool agents like survey generation and image creation. This approach works on clean demo prompts. The moment a user submits a messy, multi-intent prompt or a follow-up that contradicts earlier context, a static router breaks down. It lacks visibility into the accumulated graph state.

## Why Static Routers Break in Production

A static router evaluates a message in isolation. It looks at the latest user string, matches it against a prompt-engineered schema, and spits out a destination node. But real-world execution is stateful. 

When building a multi-agent system combining a pgvector RAG pipeline on Aurora PostgreSQL, text-to-SQL execution, and distinct tool actions, requests rarely map to a single neat category. A user might ask to generate a campaign tagline and pull specific performance metrics from a database in the same breath. A static router will force a choice, sending the query down one branch and dropping the other context entirely. 

Worse, routers often duplicate work. They parse the user's intent, extract entities, and hand off a payload, only for the downstream agent to re-parse the same text to figure out what parameters to pass into a tool or a vector search. You end up burning tokens and adding latency at every handoff.

## The Alternative: State-Driven Dynamic Routing

Instead of routing based solely on the incoming text, make the router node an inspection engine that evaluates the entire graph state. 

In a robust supervisor pattern, the central agent should read the conversation history, check existing state variables (such as active session context, retrieved database schemas, or pending tool outputs), and emit a structured decision object. This object does not just name the next node; it passes localized instructions and partial state modifications. 

```python
# Conceptual state inspection node for a multi-agent graph
def supervisory_router_node(state: AgentState) -> Command:
    current_history = state["messages"]
    current_tools_used = state.get("tool_execution_log", [])
    
    # Inspect accumulated state rather than just raw input
    decision = structured_llm_client.predict(
        history=current_history,
        executed_actions=current_tools_used,
        available_nodes=["rag_agent", "sql_agent", "tool_executor"]
    )
    
    return Command(
        update={"active_context": decision.context_patch},
        goto=decision.next_node
    )
```

By allowing the routing logic to examine what has already happened—such as verifying whether a SQL query has already been successfully executed—the system avoids infinite loops and redundant tool calls. If a RAG lookup returns low-relevance documents, the state-aware router can dynamically redirect the flow to a text-to-SQL node without requiring user intervention.

## The Counter-Argument: Latency and Cost

The obvious pushback is that inspecting full state increases token overhead on every turn. Sending a growing conversation history and execution log to a supervisory model costs more money and adds milliseconds to the time-to-first-token. 

This argument assumes you must pass raw, uncompressed history. In practice, production graphs should maintain a summarized state vector or a rolling window of recent tool traces alongside the full audit trail. The cost of a slightly larger context window for your router is negligible compared to the operational cost of debugging silent routing failures and unhandled edge cases in customer-facing workflows.

When your agents can see their own operational history, they stop acting like brittle decision trees and start behaving like cohesive systems. 

How does your current agent architecture handle ambiguous prompts that require both retrieval and database execution?
