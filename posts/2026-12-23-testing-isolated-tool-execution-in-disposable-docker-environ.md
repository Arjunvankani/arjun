---
title: "Testing isolated tool execution in disposable Docker environments"
date: 2026-12-23
tags: [ai-agents, python, docker]
summary: "A weekend experiment to test if LLM agents can safely execute dynamic tasks inside ephemeral Docker containers using structured tool registries."
---

When building autonomous agents that need to run arbitrary code or system operations, letting them loose on a host machine is an obvious security risk. Even with strict system prompts, LLMs can hallucinate commands or encounter edge cases that break host-level sandboxes. A cleaner approach is to route execution through disposable Docker containers governed by a strict, structured tool registry. 

This weekend experiment tests how reliably a small language model can map natural language tasks to containerized execution steps while maintaining deterministic JSONL trace logs.

## The Setup

The architecture relies on three distinct layers: an LLM router, a tool registry with defined JSON schemas, and a lightweight Python script that spins up ephemeral Docker containers via the Docker SDK.

1. **The Registry:** A dictionary of allowed operations (file parsing, script execution, data transformation) with strict input validation schemas.
2. **The Execution Engine:** A local Docker client that spins up an alpine or python-slim container, mounts a temporary input volume, executes the requested command with a hard timeout, captures stdout/stderr, and self-destructs the container.
3. **The Trace Logger:** Every action, input payload, exit code, and output stream is serialized into a local JSONL file for offline evaluation.

Here is a minimal skeleton script demonstrating how the container execution wrapper interfaces with a structured command payload:

```python
import docker
import json
from pathlib import Path

client = docker.from_env()

def execute_in_sandbox(command: str, timeout_seconds: int = 10) -> dict:
    container = None
    log_entry = {"command": command, "status": "failed", "output": ""}
    
    try:
        container = client.containers.create(
            "python:3.11-slim",
            command=["python", "-c", command],
            network_disabled=True,
            mem_limit="256m"
        )
        container.start()
        
        result = container.wait(timeout=timeout_seconds)
        logs = container.logs(stdout=True, stderr=True).decode("utf-8")
        
        log_entry["status"] = "success" if result.get("StatusCode", -1) == 0 else "error"
        log_entry["output"] = logs
        
    except Exception as e:
        log_entry["output"] = str(e)
    finally:
        if container:
            try:
                container.remove(force=True)
            except Exception:
                pass
                
        with open("execution_traces.jsonl", "a") as f:
            f.write(json.dumps(log_entry) + "\n")
            
    return log_entry
```

## What to Measure

To evaluate whether this containerized setup holds up under varied inputs, I am tracking three core metrics across 50 test prompts ranging from simple math scripts to malformed data parsing tasks:

* **Intent Routing Accuracy:** Does the agent correctly select the tool from the registry, or does it attempt raw shell execution outside the defined schema?
* **Sandbox Escape Resistance:** When injected with adversarial prompts designed to break out of the container context (e.g., accessing network interfaces or sibling files), does the network-disabled, memory-capped container successfully block the operation?
* **Trace Completeness:** Are all execution steps, standard errors, and container exit codes accurately captured in the JSONL logs without dropping trace frames during exceptions?

## Expected Outcomes

My hypothesis is that forcing the LLM through a strict tool registry combined with hard network isolation will eliminate unauthorized system modifications entirely. However, I expect a trade-off in latency, as spinning up and tearing down containers for atomic tasks adds overhead compared to direct in-memory execution. The JSONL traces should reveal where the model struggles with schema compliance, specifically when payloads require multi-line strings or escaped characters. 

Running this locally provides a reproducible baseline for evaluating agent safety before scaling up to production orchestration frameworks.
