---
title: "Benchmarking tool routing accuracy against registry size"
date: 2026-12-17
tags: [ai-agents, benchmarking, tool-use]
summary: "A weekend experiment design to test how tool selection accuracy degrades as your agent's tool registry grows from 5 to 50 tools."
---

When building agent systems that delegate tasks to external utilities—whether database querying, RAG pipelines, or API integrations—the easiest architecture pattern is to feed every available tool schema straight into the model's context window. 

In small prototypes with three or four tools, routing works cleanly. But as an agent evolves into a system that handles reporting, asset generation, and data lookups, tool registries swell. If you expose 30 or 40 tool declarations in the system prompt or function definitions, routing reliability starts showing cracks.

Before building complex dynamic tool retrievers or multi-tier supervisor patterns, it pays to quantify exactly where and how tool routing breaks down. Here is a reproducible weekend experiment designed to measure the breaking point of tool routing across different model sizes.

## The experimental setup

The core question is simple: **At what registry size does a model's ability to select the correct tool degrade below an acceptable operational threshold?**

To test this systematically without manual data collection, we set up a controlled test suite:

1. **Target Tools**: Define 5 distinct core tools with clear, realistic schemas (e.g., `query_database`, `search_knowledge_base`, `generate_campaign_tagline`, `fetch_metrics`, `export_csv`).
2. **Distractor Tools**: Generate batches of synthetic distractor tools with plausible descriptions and parameters (e.g., `sync_crm_contacts`, `archive_workspace_logs`, `calculate_currency_spread`).
3. **Evaluation Dataset**: A fixed dataset of 50 unambiguous user prompts, each mapped to one of the 5 core target tools (10 prompts per tool).
4. **Independent Variable**: Tool registry size ($N \in \{5, 10, 20, 30, 50\}$), where each run includes the 5 core tools plus $(N - 5)$ randomly selected distractor tools.

## The test harness

The harness feeds the fixed prompts to the model across each registry size tier and logs whether the model called the correct tool, called a distractor, hallucinated a tool name, or refused to call any tool.

```python
import json
import time
from typing import Any, Callable
from pydantic import BaseModel, Field

class ExperimentResult(BaseModel):
    prompt: str
    expected_tool: str
    selected_tool: str | None
    registry_size: int
    latency_ms: float
    is_correct: bool

def run_routing_trial(
    client: Any,
    model_name: str,
    prompts: list[dict[str, str]],
    all_tools: list[dict[str, Any]],
    registry_sizes: list[int],
) -> list[ExperimentResult]:
    results = []

    for size in registry_sizes:
        # Core tools are always the first 5; slice distractors up to `size`
        active_tools = all_tools[:size]

        for item in prompts:
            prompt = item["prompt"]
            expected = item["expected_tool"]

            start = time.perf_counter()
            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                tools=active_tools,
                tool_choice="auto",
            )
            elapsed = (time.perf_counter() - start) * 1000

            tool_calls = response.choices[0].message.tool_calls
            selected = tool_calls[0].function.name if tool_calls else None

            results.append(
                ExperimentResult(
                    prompt=prompt,
                    expected_tool=expected,
                    selected_tool=selected,
                    registry_size=size,
                    latency_ms=elapsed,
                    is_correct=(selected == expected),
                )
            )

    return results
```

## Metrics to track

Running this harness across multiple registry tiers produces clean structured telemetry. Instead of relying on qualitative spot checks, track three concrete metrics:

- **Routing Accuracy (Exact Match)**: The percentage of prompts where the agent selected the target tool out of all active tools.
- **Distractor Capture Rate**: The proportion of routing failures caused by selecting a distractor tool versus failing to trigger tool calling altogether.
- **Prompt Token Overhead & Latency**: The linear increase in request duration as schema token volume expands context usage.

## Hypotheses to test

This experiment is structured to validate or refute three architectural assumptions:

1. **The Context Cliff Hypothesis**: On smaller models (such as an 8B open weights model running locally), routing precision will not degrade linearly; it will drop sharply once the registry exceeds roughly 15 to 20 tools due to attention dispersion across similar schema docstrings.
2. **Semantic Proximity Vulnerability**: Failure modes will correlate directly with word embedding overlap between tool docstrings. If a distractor schema shares active verbs like *fetch*, *query*, or *search*, distractor capture rates will spike regardless of overall registry size.
3. **Parameter Incomplete Hallucinations**: As registry size increases, the model will not only pick the wrong tool more often, but the schemas of the correctly selected tools will experience a measurable increase in missing required fields or invalid JSON structures.

## How to run this over a weekend

You can run this setup locally using Ollama and an 8B model, then run the exact same script against an API-hosted frontier model like GPT-4o-mini. 

If the hypotheses hold and accuracy deteriorates past 15 tools, it gives you a data-backed justification for implementing a two-step routing system: using a vector index over tool schemas or a high-level router agent that narrows the tool surface before execution, rather than dumping the entire API spec into one prompt.
