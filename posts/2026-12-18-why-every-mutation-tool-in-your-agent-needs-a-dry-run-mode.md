---
title: "Why Every Mutation Tool in Your Agent Needs a Dry-Run Mode"
date: 2026-12-18
tags: [ai-agents, tool-use, langgraph]
summary: "Read-only agent tools fail safely, but state-mutating tools do not. Adding explicit dry-run modes prevents orphaned records and runaway execution loops."
---

When an agent executes a read-only tool—retrieving documentation through vector search or querying a read-replica database—a failure is usually harmless. If the model generates malformed filters or hallucinations, the search returns zero hits, the model observes the empty result, and it adjusts its query or admits it cannot find the answer.

Mutation tools behave differently. When an agent creates a marketing campaign, provisions a sandbox container, registers a survey, or inserts a row into an operational database, partial failures leave behind orphaned state. Worse, if the model encounters an unhandled error after a partial write, its default reaction in an autonomous loop is often to retry the call with slightly different parameters. This can lead to duplicate records, leaked resources, or invalid records tied to real accounts.

Adding an explicit dry-run mode to every state-altering tool contract prevents these cascading failures.

## Read tools fail safely; mutation tools leave scars

Most tool frameworks treat tool execution as a black box: the model emits JSON arguments, the application unpacks them, executes the underlying function, and returns a string or JSON payload to the context window.

This model breaks down when tools interact with external APIs or databases that have complex side effects. Consider an agent tasked with launching a new ad campaign. The process requires several steps:
1. Validating targeting parameters and geographic constraints.
2. Checking budget limits against account policies.
3. Allocating identifiers and reserving funds.
4. Writing rows to Aurora PostgreSQL and emitting an event.

If an LLM makes a subtle type error on step three, a naive tool implementation might have already written steps one and two. If the database rolls back cleanly, the LLM receives an error string, but it frequently misinterprets raw API tracebacks. It may assume the campaign was created and proceed to call downstream tools, or it may repeat the mutation with tweaked parameters, creating duplicate entries.

## The dry-run contract in tool definitions

Instead of exposing only an execute endpoint, mutation tools should accept a `dry_run: bool = False` flag in their schema. When set to `True`, the tool runs validation, parses relations, checks constraints, and returns an impact preview without committing writes.

The return schema during a dry run should include:
- `valid`: a boolean flag indicating whether the payload passes business logic.
- `diff`: a structured summary of what resources will be created, updated, or removed.
- `warnings`: soft constraints (e.g., high budget, missing optional metadata) that the model should review.
- `error`: specific, human-readable correction advice if validation failed.

By placing this in the tool schema, the agent can be prompted to simulate changes whenever it generates high-impact parameters. In a structured graph (such as a LangGraph state machine), a supervisor node or routing condition can enforce that every mutation node executes in dry-run mode first, inspects the simulated diff, and only proceeds to the live commit if validation passes.

## Implementing simulation before execution

Here is a practical pattern for a mutating tool with simulation support:

```python
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

class CampaignInput(BaseModel):
    name: str = Field(description="Name of the campaign")
    budget: float = Field(description="Daily budget limit")
    target_regions: list[str] = Field(description="ISO country codes")
    dry_run: bool = Field(
        default=True,
        description="If True, validates and returns execution plan without writing to database."
    )

def create_campaign_tool(input_data: CampaignInput) -> Dict[str, Any]:
    # 1. Schema & business rule validation
    errors = []
    if input_data.budget <= 0:
        errors.append("Budget must be greater than zero.")
    if not input_data.target_regions:
        errors.append("At least one target region must be specified.")
    
    if errors:
        return {
            "status": "validation_error",
            "errors": errors,
            "applied": False
        }

    # 2. Dry run exit point
    if input_data.dry_run:
        return {
            "status": "dry_run_success",
            "applied": False,
            "plan": {
                "action": "INSERT",
                "table": "campaigns",
                "records_to_create": 1,
                "projected_daily_cost": input_data.budget,
                "regions": input_data.target_regions
            },
            "message": "Validation passed. Call again with dry_run=False to commit."
        }

    # 3. Actual execution (committed to database)
    campaign_id = db_insert_campaign(
        name=input_data.name,
        budget=input_data.budget,
        regions=input_data.target_regions
    )
    return {
        "status": "committed",
        "applied": True,
        "campaign_id": campaign_id
    }
```

When the agent invokes the tool with `dry_run=True`, it receives an explicit execution plan. If the plan reveals an issue—such as an invalid region code—the tool returns actionable feedback in the JSON response, allowing the model to correct its inputs without leaving half-created records in the system.

## Pairing dry runs with deterministic idempotency

Dry runs protect against malformed inputs and flawed plans, but they do not solve network drops during the actual commit. If the agent calls the tool with `dry_run=False` and the HTTP connection times out, the agent cannot tell whether the database write succeeded.

To make mutations fully reliable, couple dry runs with idempotency keys. Derive an idempotency key deterministically from the graph state: for example, a hash of the current session ID, the node name, and the step index. 

Pass this key during the live call. If the connection drops and the model retries the call, the backend detects the key in the database and returns the already-created entity instead of executing a duplicate write.

## Defensive tools make robust agents

Prompt engineering can guide an agent toward reasonable actions, but it cannot guarantee reliable database mutations. If you want agents to handle enterprise operations—modifying schemas, spinning up compute, or managing active campaigns—the safety guarantees must live inside the tools themselves.

A dry-run mode costs an extra model turn, but it replaces messy rollbacks and manual database cleanups with a predictable validation loop.
