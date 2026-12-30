---
title: "Validating MCP Tool Invocations at the Transport Layer"
date: 2026-12-30
tags: [mcp, ai-agents, tool-use]
summary: "Standard MCP servers trust model inputs implicitly. Here is how to implement capability checks and argument validation before invoking tool handlers."
---

The Model Context Protocol (MCP) solves a messy problem in agent architecture: it decouples the LLM runtime from tool integrations. Instead of writing bespoke integrations for every agent framework, you run an MCP server that speaks JSON-RPC 2.0 over standard I/O or Server-Sent Events (SSE). The client asks for tools via `tools/list`, and invokes them via `tools/call`.

The protocol works reliably for connecting tools, but standard MCP server implementations share a common architectural vulnerability: they assume the caller is trusted and that valid JSON schema compliance equals safe execution.

When building agent runtimes that interface with mutating external systems, relying purely on the model's adherence to a JSON schema is insufficient. A path string can be schema-valid while attempting traversal. An ID can be schema-valid while belonging to an out-of-scope workspace. We need authorization and boundary validation before the tool logic ever executes.

## The Gap Between Schema and Authorization

When an MCP client issues a `tools/call` request, the server unpacks the method arguments and routes them to the corresponding handler. A standard tool definition might look like this:

```json
{
  "name": "read_workspace_file",
  "description": "Reads contents of a file inside the active workspace.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "path": { "type": "string" }
    },
    "required": ["path"]
  }
}
```

If the model produces `{"path": "../../../etc/passwd"}`, the payload satisfies the JSON schema perfectly. If your tool handler directly resolves that path, it leaks environment state. 

Schema validation checks *shape*, not *permission*. In production agent systems, you cannot expose your raw operating system or database layer directly to an MCP server without inserting a capability validation layer between transport deserialization and handler invocation.

## Intercepting `tools/call` with Capability Context

To fix this, tool handlers must not be standalone functions with open-ended access. Instead, every invocation must run through a validation wrapper that receives both the untrusted arguments and a scoped session context. 

The server should verify three criteria before executing any tool logic:
1. **Scope confinement:** Does the input parameter resolve strictly inside the authorized execution context (e.g., a specific workspace directory, tenant ID, or database schema)?
2. **Permission flags:** Is the active agent session permitted to execute mutating actions, or is it operating under a read-only budget?
3. **Payload integrity:** Are the deserialized types matching expected runtime boundaries (e.g., path traversal checks, maximum string lengths, array bounds)?

Here is a generic Python pattern for wrapping an MCP tool dispatcher with a capability-aware gatekeeper:

```python
from pathlib import Path
from typing import Any, Callable, Dict

class SecurityException(Exception):
    pass

class ToolContext:
    def __init__(self, workspace_root: Path, read_only: bool = False):
        self.workspace_root = workspace_root.resolve()
        self.read_only = read_only

def safe_tool(mutating: bool = False):
    def decorator(handler: Callable[[Dict[str, Any], ToolContext], Dict[str, Any]]):
        def wrapper(arguments: Dict[str, Any], context: ToolContext) -> Dict[str, Any]:
            if mutating and context.read_only:
                raise SecurityException("Execution rejected: Session is in read-only mode.")
            
            # Resolve and contain path parameters
            for key, value in arguments.items():
                if "path" in key.lower() and isinstance(value, str):
                    target_path = (context.workspace_root / value).resolve()
                    if not target_path.is_relative_to(context.workspace_root):
                        raise SecurityException(f"Path traversal detected in argument '{key}'.")
                    arguments[key] = str(target_path)
                    
            return handler(arguments, context)
        return wrapper
    return decorator

# Example tool registration
@safe_tool(mutating=False)
def read_workspace_file(arguments: Dict[str, Any], context: ToolContext) -> Dict[str, Any]:
    target = Path(arguments["path"])
    if not target.exists():
        return {"error": "File not found"}
    return {"content": target.read_text(encoding="utf-8")}
```

## Keeping Execution Scoped

Notice that the tool definition advertised to the model does not change. We do not pollute the LLM prompt with parameters like `workspace_root` or `allow_mutations`. Passing boundary controls inside the LLM prompt introduces prompt injection risk; an adversarial user could instruct the model to rewrite its own context parameter.

Instead, the execution environment injects the `ToolContext` dynamically during request processing. When the MCP server receives a JSON-RPC message, it reads the active session ID, fetches the corresponding session context from internal state, and passes it into the wrapped handler.

If the validation checks fail, the wrapper catches the error and serializes a clean error object back through JSON-RPC:

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "error": {
    "code": -32602,
    "message": "Invalid params: Path traversal detected in argument 'path'."
  }
}
```

This returns an actionable failure message to the model without crashing the transport process or executing an unsafe operation. The model can inspect the error response and issue a corrected path in its next turn.

## Enforcing Boundaries at the Edge

Decoupling tools via protocols like MCP is the right direction for agent engineering. But standardization of transport formats should not come at the cost of execution security. 

Do not allow MCP handlers to run raw shell commands, access root filesystems, or execute mutating queries based solely on JSON schema parsing. Treat every payload crossing the transport layer as untrusted user input, isolate your execution contexts, and validate your capabilities before invoking your tools.
