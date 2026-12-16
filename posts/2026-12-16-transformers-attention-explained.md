---
title: "Attention, explained without equations"
date: 2026-12-16
tags: [neural-networks, llm, explainer]
summary: "The core idea behind every LLM is simpler than it sounds: each word decides which other words to look at."
---

Every modern language model, GPT, Claude, Gemini and the rest, is built on the transformer, and the transformer is built on one idea: **attention**. You can understand it without a single equation.

## The problem attention solves

Take the sentence: "The ad didn't perform because *it* was too long." What does "it" refer to? You know it's the ad, not the performance. To understand a word, you need to look at other words, and which words matter depends on the sentence.

## The idea

For every word, the model asks: **which other words in this sentence are relevant to me, and how much?**

Each word produces three things:

- A **query**: what am I looking for?
- A **key**: what do I offer?
- A **value**: what information do I carry?

A word compares its query to every other word's key. Good matches get high scores. The word then builds its new meaning as a weighted mix of the values, mostly from the words that matched best.

So "it" ends up absorbing meaning from "ad", because they match strongly.

## Many heads, many layers

Transformers run several attention "heads" in parallel. One might track grammar, another references, another topic. And they stack many layers, so meanings get refined again and again.

## Why it changed everything

Earlier models read text one word at a time, and struggled to connect distant words. Attention lets every word look at every other word directly, and it's highly parallel, so it trains efficiently on modern hardware. That combination is why models could scale to what we use today.

The homepage of this site has a little visualisation of this: type a sentence and watch the attention lines connect the words.
