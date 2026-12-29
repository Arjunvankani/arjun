---
title: "Testing Intent Latency Across Local Ollama vs Cloud APIs"
date: 2026-12-29
tags: [agents, llm, evaluation]
summary: "A weekend experiment setup to measure latency overhead when swapping local Ollama models for cloud providers inside an agent routing layer."
---

When building multi-agent architectures that rely on dynamic routing, latency quickly becomes the primary bottleneck. Every time a user request enters the system, a router must inspect the query, evaluate available tools or sub-agents, and decide the next execution step. Swapping the underlying model from a massive cloud API to a local instance changes the dynamics of this loop entirely.

This weekend experiment provides a reproducible harness to measure and compare the latency and correctness overhead of routing intents through local models versus cloud-hosted endpoints.

## The Experimental Setup

The goal is to isolate the router component from the execution engines. I use a fixed set of fifty test prompts spanning four distinct intent categories: RAG queries, text-to-SQL tasks, survey generation, and image creation. 

The harness compares three model configurations:
1. A small local model running via Ollama.
2. A mid-tier fast cloud model.
3. A large frontier cloud model.

For each prompt, the script logs time-to-first-token, total generation time, and whether the model output matches the expected tool schema. I run each prompt ten times per model to account for network jitter and local hardware throttling. 

```python
import time
import requests

PROMPTS = [
    {"text": "Find recent survey results about remote work", "expected": "survey_agent"},
    {"text": "Generate a SQL query for total revenue by month", "expected": "sql_agent"},
]

def benchmark_router(endpoint_url, model_name, payload):
    headers = {"Content-Type": "application/json"}
    start_time = time.perf_counter()
    
    response = requests.post(endpoint_url, json={"model": model_name, "prompt": payload, "stream": False}, headers=headers)
    
    duration = time.perf_counter() - start_time
    success = response.status_code == 200
    return {"duration": duration, "success": success}
```

## What to Measure

To evaluate whether a local model is viable for production routing, data collection focuses on three distinct metrics:

1. P95 Routing Latency: The tail latency of the classification step. In a multi-agent system, a slow router cascades delays down to every subsequent tool execution.
2. Classification Accuracy: The percentage of test prompts where the model selects the exact tool or agent required by the task schema.
3. Fallback Frequency: How often the model fails to return a valid structured output, forcing a programmatic retry or a clarifying question to the user.

## Expected Outcomes and Hypotheses

Running this benchmark usually highlights clear trade-offs rather than a single winner. 

The first hypothesis is that local Ollama models will exhibit significantly lower variance in P95 latency because they bypass external network round-trips, but they will drop in accuracy on ambiguous prompts that require deeper semantic parsing. 

The second hypothesis is that cloud APIs will maintain high classification accuracy even on poorly phrased inputs, but their latency tail will stretch unpredictably under regional API rate limits. 

By running this experiment locally, I can determine the exact threshold where hardware constraints outweigh the cost savings of self-hosted routing.
