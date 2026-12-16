---
title: "Context engineering is the new prompt engineering"
date: 2026-12-16
tags: [llm, agentic-ai, prompt-engineering]
summary: "For agents, what you put in the model's context window matters more than how you word the instructions."
---

"Prompt engineering" made sense when an LLM call was one instruction and one question. Agents are different. Their context window fills with system instructions, tool definitions, retrieved documents, tool results, memory and conversation history. The quality of the output depends mostly on **what's in that window**, not on clever wording.

That's why people now talk about context engineering.

## The questions it asks

- **What does the model need for this step?** Not everything you have; what's relevant now.
- **What's distracting it?** Old tool outputs, irrelevant documents, long histories.
- **What's missing?** The one fact, definition or example it needs to get this right.
- **Where is it placed?** Instructions, data and examples clearly separated.

## Techniques I use

1. **Retrieve, don't stuff.** Pull only the relevant documents for each step.
2. **Summarise history.** Replace long conversations with a running summary plus the last few turns.
3. **Trim tool outputs.** Return the fields that matter, not whole API responses.
4. **Load tools on demand.** An agent with fifty tools loaded at once gets confused. Show the relevant ones.
5. **Use sub-agents.** Give a focused task to a sub-agent with a clean context, and bring back only its result.
6. **Keep stable parts first.** System instructions and tool definitions at the start make prompt caching effective.

## Why it matters

Bigger context windows didn't solve this. Models still do worse when the important information is buried in noise, and every extra token costs money and time.

The best agent engineers I know think less about magic phrases and more like editors: what does this step need to see, and what should be cut?
