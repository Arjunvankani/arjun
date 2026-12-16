---
title: "Checking video ads for misleading claims with a LangGraph workflow"
date: 2026-12-16
tags: [agentic-ai, langgraph, computer-vision]
summary: "How Brand Guardian turns a video ad into text, finds the relevant ad rules, and flags each risky claim with the rule it breaks."
---

Ad compliance review is slow, repetitive and important. Someone watches every video, reads every on-screen line, and checks claims against a long rulebook. I built Brand Guardian to do the first pass.

## The workflow

It's a LangGraph graph with a few clear stages:

1. **Extract.** Azure Video Indexer pulls the spoken transcript and on-screen text from the video, with timestamps.
2. **Find claims.** A model lists the factual or promotional claims in that text: "doubles your savings", "clinically proven", "number one in India".
3. **Retrieve rules.** For each claim, Azure AI Search finds the most relevant rules from the compliance guidelines.
4. **Judge.** A model compares each claim to its retrieved rules and decides: fine, needs evidence, or likely misleading, with the rule quoted.
5. **Report.** The output is a list of flagged moments with timestamps, so a reviewer can jump straight to them.

## Why a graph, not one big prompt

One prompt with the whole transcript and the whole rulebook works in a demo and falls apart on long videos and big rulebooks. Splitting the job means each step gets only what it needs, each step can be tested on its own, and a failure in one doesn't silently corrupt the rest.

## Keeping a human in charge

Brand Guardian doesn't approve or reject ads. It points a reviewer at the parts worth their attention and tells them which rule to check. The reviewer decides.

That's the pattern I believe in for compliance work: the AI does the reading, the human does the judging, and every flag comes with the evidence to check it quickly.
