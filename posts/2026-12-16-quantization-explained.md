---
title: "Quantization: how big models fit on small hardware"
date: 2026-12-16
tags: [llm, machine-learning, edge-ai]
summary: "Storing weights with fewer bits makes models smaller and faster, usually with a small accuracy cost. Here's the trade-off."
---

A model's weights are numbers. By default they're stored with 16 or 32 bits each. Quantization stores them with fewer bits, such as 8 or 4. That makes a model much smaller in memory, and often faster.

## Why it matters

Memory is usually what stops you running a model. A model that needs a large GPU at 16-bit precision may fit on a much smaller card, or even a laptop, at 4 bits. That's how many people run open models locally.

## The trade-off

Fewer bits means less precision. Small rounding errors add up. Modern quantization methods are clever about where precision matters most, so the accuracy loss at 8 bits is often negligible, and at 4 bits often acceptable. Below that, quality usually drops noticeably.

The loss isn't uniform. Some tasks, like careful reasoning or maths, can suffer more than casual chat. You have to test.

## Two kinds

- **Post-training quantization:** take a trained model and quantize it. Quick and common.
- **Quantization-aware training:** train with quantization in mind. More work, better results at low bit widths.

## Where I use it

- **Local and edge deployments**, where memory is fixed.
- **Cost reduction** for self-hosted models.
- **QLoRA fine-tuning**, where the frozen base model is quantized to save memory.

## How to decide

Run your eval set on the full-precision model and on each quantized version. Pick the smallest version whose scores you can accept. Don't trust general benchmarks; your task is what counts.

Quantization is one of the main reasons capable AI now runs on ordinary hardware.
