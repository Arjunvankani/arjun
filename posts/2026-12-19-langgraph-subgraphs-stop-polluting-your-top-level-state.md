---
title: "LangGraph Subgraphs: Stop Polluting Your Top-Level State"
date: 2026-12-19
tags: [langgraph, ai-agents, python]
summary: "Shoving every specialist agent's scratchpad into one shared LangGraph state creates invisible bugs. Here is how I isolate child agent state with subgraphs."
---

When you build your first multi-agent system in LangGraph, putting everything into a single shared `TypedDict` feels convenient. You have a router, a retrieval node, a text-to-SQL node, and a few execution tools. Adding keys like `sql_query`, `retrieved_docs`, `tool_call_history`, and `generation_draft` to the main state dictionary takes five seconds, and every node can read whatever it needs.

That approach falls apart the moment your system handles real user workflows.

Once you have distinct domain agents—say, an analytics agent writing database queries, a RAG agent querying vector storage, and a creative agent calling generative tools—a single shared state creates hidden coupling. A node in your text-to-SQL flow might accidentally read stale retrieval chunks from a prior turn. Your checkpoint payload bloats with gigabytes of intermediate JSON. Most painfully, writing unit tests for an individual agent requires mocking the entire top-level state schema.

The clean solution is straightforward: treat specialist agents as compiled subgraphs with their own scoped state.

## The Problem with Monolithic State

In LangGraph, state updates are returned as partial dictionaries and merged via reducers. If your top-level state contains every scratchpad key used by downstream tools, two problems emerge immediately:

1. **Schema pollution:** Your root schema reflects implementation details of child nodes rather than the core conversation contract (usually user input, routing decisions, and final synthesized messages).
2. **State bleed across turns:** If the user asks a question that routes to text-to-SQL, followed by a follow-up that routes to RAG, old SQL execution artifacts linger in the global checkpoint unless you explicitly write teardown logic.

An agent should only know what it needs to execute its specific task, and the supervisor graph should only care about what the agent outputs.

## Designing Isolated Subgraph Schemas

LangGraph allows you to embed a compiled graph as a node inside another graph. When you do this, you can define an explicit input and output schema for the child graph that differs entirely from the parent graph's state.

Consider a multi-agent system where a supervisor routes queries to an analytical SQL agent. The parent graph only needs to provide the user's natural language question and receive an answer or tabular summary. The child agent, however, needs internal state for SQL syntax generation, dialect validation, schema lookups, and execution errors.

Here is how to set up that boundary cleanly:

```python
from typing import TypedDict, Annotated
import operator
from langgraph.graph import StateGraph, START, END

# Parent graph state: lightweight, conversational
class ParentState(TypedDict):
    query: str
    final_response: str
    selected_route: str

# Subgraph state: strictly scoped to the SQL agent
class SQLAgentState(TypedDict):
    query: str
    generated_sql: str
    raw_results: list[dict]
    retry_count: int
    error: str | None
    formatted_answer: str

def generate_sql_node(state: SQLAgentState) -> dict:
    # Generates SQL based on the user query
    return {"generated_sql": "SELECT COUNT(*) FROM campaigns WHERE status = 'active';"}

def execute_sql_node(state: SQLAgentState) -> dict:
    # Runs the query against the database
    return {"raw_results": [{"count": 42}], "formatted_answer": "There are 42 active campaigns."}

# Build and compile the child graph
sql_builder = StateGraph(SQLAgentState)
sql_builder.add_node("generate_sql", generate_sql_node)
sql_builder.add_node("execute_sql", execute_sql_node)
sql_builder.add_edge(START, "generate_sql")
sql_builder.add_edge("generate_sql", "execute_sql")
sql_builder.add_edge("execute_sql", END)
sql_subgraph = sql_builder.compile()

# Subgraph adapter node in the parent graph
def call_sql_agent(state: ParentState) -> dict:
    # Translate parent state to child input
    child_input: SQLAgentState = {
        "query": state["query"],
        "generated_sql": "",
        "raw_results": [],
        "retry_count": 0,
        "error": None,
        "formatted_answer": "",
    }
    
    child_output = sql_subgraph.invoke(child_input)
    
    # Return only what the parent graph cares about
    return {"final_response": child_output["formatted_answer"]}

# Build parent graph
parent_builder = StateGraph(ParentState)
parent_builder.add_node("sql_specialist", call_sql_agent)
parent_builder.add_edge(START, "sql_specialist")
parent_builder.add_edge("sql_specialist", END)
parent_app = parent_builder.compile()
```

## Why Explicit Adapter Nodes Beat Implicit Key Overlap

LangGraph allows subgraphs to inherit keys implicitly if the parent and child state schemas share identical field names. While this works for quick scripts, in production I prefer using an explicit node function—like `call_sql_agent` above—to wrap the subgraph invocation.

Writing an explicit adapter gives you three immediate operational advantages:

- **Strict contract enforcement:** You control exactly what gets mapped into the child and what gets mapped back out. You never risk intermediate variables accidentally leaking into your persistence checkpoints.
- **Independent unit testing:** You can write deterministic tests against `sql_subgraph` using its own mock inputs, completely detached from the supervisor's session or history schema.
- **Isolated error handling:** If the child graph encounters an unrecoverable database timeout or parse error, your adapter node can catch it, format a fallback explanation, and prevent the parent graph's checkpoint from halting completely.

## The Payoff in Production

When building multi-agent architectures where multiple specialist agents run alongside each other—such as RAG, SQL generation, and specific tool mutations—state hygiene becomes your main defense against unpredictable LLM loops. 

Treating subgraphs as isolated state machines with narrow, typed interfaces keeps your checkpoint storage small, eliminates phantom state bugs between turns, and lets you refactor a specialist agent without rewriting your routing layer.
