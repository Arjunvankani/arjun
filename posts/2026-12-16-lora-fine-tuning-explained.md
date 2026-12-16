---
title: "LoRA fine-tuning: why you can adapt a huge model on one GPU"
date: 2026-12-16
tags: [llm, fine-tuning, machine-learning]
summary: "Low-rank adaptation trains a tiny set of extra weights instead of the whole model. Here's the idea and when to use it."
---

Fully fine-tuning a large language model means updating billions of weights, which needs serious hardware. LoRA, low-rank adaptation, made fine-tuning practical for normal teams.

## The idea

Instead of changing the model's original weights, LoRA **freezes them** and adds small trainable matrices alongside some layers. The insight is that the change needed to adapt a model to a task can be represented with far fewer numbers than the full weight matrix: a "low-rank" update.

You train only these small add-ons. They're often a tiny fraction of the model's size.

## Why that's a big deal

- **Less memory:** you don't store gradients and optimizer state for the whole model.
- **Small files:** a LoRA adapter can be megabytes, not gigabytes.
- **Swappable:** one base model, many adapters for different tasks or customers.
- **QLoRA** goes further by loading the frozen base model in reduced precision, so even larger models fit on a single GPU.

## When I'd use it

- Teaching a consistent **format or style** that prompting can't hold reliably.
- **Classification or extraction** tasks with plenty of labelled examples.
- Making a **smaller model** match a bigger one on a narrow task, to cut cost and latency.

## When I wouldn't

- When the problem is **missing knowledge**. Fine-tuning is a poor way to add facts that change; that's what retrieval is for.
- When good prompting and a few examples already work.
- When you don't have an eval set. Without one, you can't tell if the fine-tune helped.

## My rule

Prompting first, retrieval for knowledge, fine-tuning for behaviour. And always measure before and after on the same test set.
