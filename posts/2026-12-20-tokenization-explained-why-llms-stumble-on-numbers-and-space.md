---
title: "Tokenization explained: why LLMs stumble on numbers and spaces"
date: 2026-12-20
tags: [llms, tokenization, machine-learning]
summary: "How byte-pair encoding turns text into integers, why it causes edge-case failures in code and numbers, and what agent builders must watch for."
---

When an LLM fails to reverse a five-letter word, drops a bracket in a SQL query, or hallucinates basic arithmetic, developers often blame the model's reasoning capabilities. Most of the time, the failure happened before the neural network executed a single matrix multiplication. It happened during tokenization.

Large language models do not process characters, words, or sentences. They process arrays of integers representing tokens drawn from a fixed vocabulary. Understanding how that translation works is essential for debugging agents, parsing structured outputs, and optimizing prompt token budgets.

## How BPE turns text into integers

Modern LLMs—including GPT-4o, Claude, and Llama 3—use variants of Byte-Pair Encoding (BPE). BPE is a data compression algorithm adapted for natural language.

Training a tokenizer starts with raw bytes or unicode characters as the base vocabulary. The algorithm scans a large corpus, finds the most frequently co-occurring pair of adjacent tokens, merges them into a single new token, and adds that token to the vocabulary. It repeats this process tens of thousands of times until the vocabulary reaches a target size (typically between 32,000 and 200,000 tokens).

Common words like `database` or `vector` become single tokens. Infrequent words, variable names, or unusual spellings get split into multiple subword fragments.

Here is what that looks like in Python using OpenAI's `tiktoken`:

```python
import tiktoken

enc = tiktoken.get_encoding("cl100k_base")

# The space before a word creates a completely different token
tokens_no_space = enc.encode("SELECT")     # [14749]
tokens_with_space = enc.encode(" SELECT")   # [383, 38148] -> [" ", "SELECT"]

# Numbers are not split into uniform digits
number_tokens = enc.encode("1234567890")   # [4282, 33543, 62961] -> ["123", "456", "7890"]

print("Decoded chunks:", [enc.decode([t]) for t in number_tokens])
# Output: ['123', '456', '7890']
```

Because tokenizers greedily match the longest subwords in their dictionary, the exact breakdown of your text depends entirely on where token boundaries fall.

## The whitespace trap

In tokenization, whitespace is not an invisible separator; it is part of the token itself. In most BPE implementations, leading spaces are bound to the front of words.

The string `"user"` and the string `" user"` (with a leading space) produce entirely different integer IDs. This creates subtle bugs in agent workflows:

1. **Few-shot examples**: If you provide few-shot examples in a prompt and forget consistent spacing after delimiters (like `Input:` vs `Input: `), you present different token distributions to the attention heads.
2. **Grammar and constrained decoding**: If you constrain an agent's output to valid JSON keys, forcing the model to emit `"{"name"` might fail if the model naturally expected `"\n  \"name"` as a single compound token.
3. **Prefix matching in routers**: When matching agent intent via log probabilities or prefixes, trailing whitespace differences can cause the model to assign probability to unexpected token branches.

## Why arithmetic breaks on token boundaries

Humans process multi-digit arithmetic using positional notation, operating digit by digit from right to left. An LLM sees arbitrary clumps of digits.

In the code snippet above, `1234567890` was split into three chunks: `"123"`, `"456"`, and `"7890"`. If you instead passed `123 456 7890`, each number would tokenize differently. Because the network's attention layers receive these grouped chunks as opaque symbol IDs, it has to learn complex lookup tables across token boundaries rather than applying a clean digit-wise algorithm.

Newer tokenizers (like Llama 3's `tiktoken` profile) split individual digits into separate tokens during preprocessing to help with math. But if you work with older or smaller models, feeding large numbers directly into prompts without delimiters will consistently degrade numerical reasoning.

## Multilingual token bloat

BPE vocabularies are heavily biased toward English text and common programming languages. A single English word usually maps to one or two tokens. 

In languages that use non-Latin scripts—like Hindi or Gujarati—the same amount of semantic information can consume three to five times as many tokens. A short sentence that takes 15 tokens in English can easily cost 60 tokens in Hindi because the tokenizer falls back to individual byte-level representations. 

For developers building agent pipelines outside purely English environments, this causes two immediate issues:
- **Context window consumption**: Your effective context limit is cut by more than half.
- **Latency and API costs**: Autoregressive models generate one token per step. Triple the tokens means triple the generation latency and triple the inference bill.

## Practical rules for agent builders

When designing tool schemas, prompts, and database queries for agents, keep these principles in mind:

- **Separate digits when accuracy matters**: If you need an agent to parse serial numbers, IDs, or perform basic math without external tools, space-separate the digits (`1 2 3 4`) or format them as distinct fields.
- **Normalize whitespace**: Always strip trailing whitespace from prompt templates and system prompts before sending them to the API.
- **Watch JSON schema indentation**: Minified JSON (`{"key":"value"}`) uses fewer tokens and reduces the chance of indentation token fragmentation compared to pretty-printed JSON.

Tokenization is the lens through which a model perceives the world. If you know where that lens distorts text, you can structure your prompts and tool inputs so the model never has to guess what it is looking at.
