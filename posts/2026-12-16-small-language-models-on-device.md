---
title: "Small language models: when a 3B model beats a giant one"
date: 2026-12-16
tags: [llm, machine-learning, edge-ai]
summary: "For narrow, high-volume tasks, small models are faster, cheaper and private. Here's how I decide."
---

The biggest models get the headlines. In production, a lot of work is done by small ones, often a few billion parameters, running cheaply in the cloud or directly on a device.

## Where small models win

- **Classification and routing:** "which agent should handle this?" rarely needs a frontier model.
- **Extraction:** pulling fields from text in a known format.
- **Simple rewriting and formatting.**
- **On-device and offline use:** phones, laptops, edge devices, factories.
- **Privacy-sensitive data** that shouldn't leave a machine.
- **High volume:** millions of calls where cost per call dominates.

## Where they struggle

- Complex reasoning and long multi-step tasks.
- Broad world knowledge.
- Long, messy contexts.
- Following complicated instructions reliably.

## How to make them work

1. **Narrow the task.** A small model doing one well-defined job beats a small model doing everything.
2. **Fine-tune** with LoRA on examples from your domain, often generated or labelled with help from a larger model.
3. **Retrieve knowledge** instead of expecting the model to know it.
4. **Quantize** to run on modest hardware.
5. **Fall back** to a larger model when confidence is low.

## The pattern I like

A cascade: a small, fast model handles most requests; uncertain or complex ones escalate to a bigger model. You get most of the quality at a fraction of the cost.

The right question isn't "which is the best model?" It's "what's the smallest model that passes my eval set for this step?"
