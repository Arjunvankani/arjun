---
title: "Function Calling Under the Hood: How GPT and Claude Differ"
date: 2026-12-26
tags: [ai-agents, llms, api-design]
summary: "OpenAI and Anthropic handle tool use with fundamentally different wire protocols, message lifecycles, and error states. Here is how they actually differ."
---

When you build an agent in a framework like LangGraph, it is easy to view tool calling as a solved abstraction: pass a schema, inspect the returned arguments, call your local function, and return the result. 

In production, that abstraction leaks quickly. OpenAI and Anthropic approach function calling with different wire protocols, different message structures, and different assumptions about how an LLM should think before invoking external code. If you switch between GPT-4o and Claude 3.5 Sonnet without understanding those mechanics, your agent loops will hit validation errors and malformed histories.

Here is what happens under the hood when both models interact with your tools.

## The Mental Model: Distinct Message Roles vs. Content Blocks

The first major difference is how each API represents a tool call in the conversation history.

OpenAI treats tool invocations as specialized top-level message events. When a GPT model decides to run a tool, the assistant message contains a `tool_calls` array. To return the output, you append a new message with a dedicated `tool` role, referencing the `tool_call_id`.

```json
// OpenAI return turn
{
  "role": "tool",
  "tool_call_id": "call_abc123",
  "content": "{\"status\": \"active\", \"tier\": \"growth\"}"
}

// Anthropic return turn
{
  "role": "user",
  "content": [
    {
      "type": "tool_result",
      "tool_use_id": "toolu_abc123",
      "content": "{\"status\": \"active\", \"tier\": \"growth\"}"
    }
  ]
}
```

Anthropic does not have a `tool` role. Claude treats everything as structured content blocks inside standard `assistant` and `user` turns. 

When Claude calls a tool, the assistant message contains an array of blocks: some can be `text` blocks where the model reasons aloud, followed by a `tool_use` block containing the arguments. To supply the result, you do not create a third role. You send a `user` message containing one or more `tool_result` blocks.

This difference seems cosmetic until you need to sanitize or rebuild conversation state. Claude requires that every `tool_use_id` emitted in an assistant turn is answered in the immediate next user turn. If your agent encounters an exception and skips an ID, or if you split parallel tool responses across multiple round-trips, Anthropic’s API rejects the request with a 400 error. OpenAI is more forgiving about message ordering, though skipping IDs will degrade retrieval context.

## Interleaving Thought and Action

Before Claude generates a `tool_use` block, it often emits an ordinary text block explaining *why* it is selecting that tool and what parameters it extracted. Anthropic trained Claude to do this natively. You get intermediate reasoning and structured execution in a single inference call.

GPT models historically struggled with this interleaving. Standard GPT-4o typically outputs either text *or* tool calls in a single turn. If you want a GPT model to explain its rationale before invoking a mutation, you often have to prompt it explicitly to fill a `reasoning` field inside the tool's JSON schema itself.

While OpenAI's reasoning-focused models produce chain-of-thought tokens internally, their raw tool APIs still separate tool calls from normal chat completions. Claude's approach of mixing text blocks and tool blocks in the same assistant stream makes streaming UX simpler: you can render the agent’s explanation to the user while your backend starts spinning up the tool execution in parallel.

## Parallel Calls and Partial Failures

Both providers support parallel tool calling by default. If a user asks to compare two accounts, both models can emit two tool calls simultaneously.

How they handle failure is where they split:

1. **Explicit Error Flags:** Anthropic’s `tool_result` block accepts an `is_error: true` parameter. When passed, Claude understands natively that the tool execution failed (for example, a database timeout or a permission denied exception) and adjusts its subsequent completion to recover or apologize.
2. **Text-Encoded Errors:** OpenAI has no native error flag on the tool message. You must serialize the error message into the `content` string (e.g., `{"error": "Connection timed out"}`). The model has to infer from the text content that the execution did not succeed.

In practice, Claude handles structured retries and fallback tools more reliably when `is_error` is set to true, because its fine-tuning treats that flag as an explicit signal of system failure rather than standard tool payload data.

## Schema Strictness and Constrained Decoding

OpenAI has a distinct advantage in parameter adherence: Structured Outputs (`strict: true`). 

When you enable `strict: true` on an OpenAI tool definition, the API compiles your JSON schema into a context-free grammar. During generation, the model's token probabilities are constrained so that it is mathematically impossible to output keys not defined in the schema, violate types, or generate malformed JSON syntax.

Anthropic does not currently provide an identical constrained decoding toggle at the inference engine level. Claude relies on instruction tuning and internal XML parsing to format arguments according to your schema. While Claude 3.5 Sonnet rarely deviates on valid schemas, it can occasionally introduce subtle hallucinations—like omitting a required property or adding an optional property that was not defined—if the schema contains deeply nested objects.

## Practical Takeaways for Agent Builders

If you are designing agent runtimes to support both model families:

- **Normalize around content blocks:** It is easier to convert an internal block-based state (Anthropic style) into OpenAI's `tool` role format than the other way around. Keep your state representation flexible enough to support thoughts alongside tool calls.
- **Enforce strict schemas on GPT, simplify schemas on Claude:** Use OpenAI's `strict: true` for zero-error JSON parsing, but keep schemas flatter and avoid heavy nesting when routing to Claude to avoid schema drift.
- **Pair your IDs strictly:** Always ensure your agent loop resolves every pending tool call before emitting another turn. Even if OpenAI tolerates orphaned IDs, Claude will throw a schema validation error.
