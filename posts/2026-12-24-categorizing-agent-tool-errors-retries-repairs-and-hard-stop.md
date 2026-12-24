---
title: "Categorizing Agent Tool Errors: Retries, Repairs, and Hard Stops"
date: 2026-12-24
tags: [ai-agents, tool-use, langgraph]
summary: "Opaque tool errors trap agents in hallucination loops. Here is how to structure tool return payloads so models can actually self-correct."
---

When an LLM agent fails during tool execution, the failure usually happens in one of two places: the model generated bad arguments, or the external service failed. 

Treating both failures the same way is a fast path to broken production runs. If an external API returns a `503 Service Unavailable` and you feed that raw text back into the agent loop, the model will often rephrase its arguments and call the exact same failing endpoint four more times. Conversely, if the model passes a malformed date string and the tool raises an unhandled Python `ValueError`, the entire agent execution crashes instead of giving the model a chance to fix its typo.

If you want an agent to self-correct reliably, you have to treat tool errors as structured prompt feedback rather than uncaught runtime exceptions.

## The Three Categories of Tool Failure

Every tool execution in an agentic workflow should resolve to one of three outcomes:

1. **Repairs (Agent Mistakes):** The schema validation failed, a required foreign key was missing, or a date was formatted as `MM/DD/YYYY` instead of `YYYY-MM-DD`. These are deterministic client errors. The model caused them, and the model can fix them if you provide precise feedback.
2. **Retries (Transient Failures):** The downstream service timed out, hit a rate limit, or dropped a socket connection. The model did nothing wrong. Changing the parameters will not help. These should be intercepted at the infrastructure layer with exponential backoff before the model ever sees them.
3. **Hard Stops (Terminal Failures):** The resource does not exist, permissions are missing, or a safety guardrail was triggered. The model must not retry this action; it needs to explain the failure to the user or pick an entirely different path.

When an unhandled exception bubbles up to your orchestrator, the agent lacks the context to decide which category it is dealing with. 

## Returning Structured Feedback Instead of Stack Traces

Instead of letting tools raise exceptions, wrap tool invocations so they always return a standard JSON payload. When an error is repairable, the tool response should explicitly state what parameter failed, what the expected format was, and what values are permitted.

Here is a practical pattern for wrapping tool executions in Python:

```python
from functools import wraps
from typing import Any, Callable, Dict
from pydantic import ValidationError

def safe_tool(func: Callable[..., Any]) -> Callable[..., Dict[str, Any]]:
    @wraps(func)
    def wrapper(*args, **kwargs) -> Dict[str, Any]:
        try:
            result = func(*args, **kwargs)
            return {"status": "success", "data": result}
        except ValidationError as e:
            # Model generated invalid arguments according to Pydantic schema
            field_errors = [
                f"Field '{err['loc'][0]}': {err['msg']} (input was: {err.get('input')})"
                for err in e.errors()
            ]
            return {
                "status": "error",
                "category": "repairable",
                "message": "Argument validation failed. Fix the parameters before retrying.",
                "details": field_errors,
            }
        except PermissionError as e:
            # Terminal error: Model should not attempt this again
            return {
                "status": "error",
                "category": "terminal",
                "message": f"Action unauthorized: {str(e)}. Do not retry with altered parameters.",
            }
        except Exception as e:
            # Unexpected runtime error
            return {
                "status": "error",
                "category": "runtime_failure",
                "message": f"Tool execution failed internally: {str(e)}",
            }
    return wrapper
```

By returning `status: "error"` inside the normal tool response channel, the model receives the message directly in its next context window update. 

The prompt guidance here matters. When a validation error occurs, returning the exact field name and the offending value gives the LLM clear boundaries. In practice, modern instruction-tuned models fix argument mismatches on their first retry roughly 80% to 90% of the time when given explicit field errors, compared to blind guessing when handed an arbitrary string dump.

## Protecting Multi-Agent Boundaries

In multi-agent architectures—such as routing between a text-to-SQL agent, a RAG agent, and transactional tool agents—unhandled tool errors are contagious. 

If a sub-agent executing a database query crashes, the parent router often interprets the silence or raw stack trace as an intent failure and routes the same query to a vector search agent instead. Suddenly, a simple SQL syntax error degrades into a RAG search that surfaces stale or irrelevant documents to the user.

To prevent this cascading confusion:

- **Enforce a repair budget:** Allow the agent to repair a tool call at most once or twice. If a model fails schema validation twice in a row, treat it as a hard stop. Continuing past two retries almost always leads to parameter thrashing.
- **Shield transient errors from the LLM:** Handle network timeouts, database pool exhaustion, and upstream 5xx errors using standard code-level retry loops (like Tenacity or native HTTP client retries). The LLM's context window is the slowest and most expensive place to handle a network blip.
- **Instruct the router on failure modes:** Ensure your system prompts explicitly teach the model how to interpret a `terminal` category error. When a tool says an operation is unauthorized or impossible, the agent should immediately stop execution and state the constraint clearly to the user.

Tools are the hands of an agent system. When an action fails, returning structured, categorized diagnostics ensures the model understands whether it needs to correct its hand placement or stop reaching entirely.
