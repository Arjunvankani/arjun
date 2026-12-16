---
title: "Vision-language models in practice: what they're good at today"
date: 2026-12-16
tags: [computer-vision, llm, opencv]
summary: "Models that read images and text together have changed computer vision work. Here's where I'd use them and where classic CV still wins."
---

Vision-language models (VLMs) take an image and a question and answer in text. GPT, Claude and Gemini models all accept images, and open models do too. With OpenCV 5 adding support for running vision-language models, they're reaching edge pipelines as well.

## Where VLMs shine

- **Describing scenes** and answering open questions about them.
- **Reading documents, charts and screenshots**, including layout.
- **Flexible classification** without training: "Is this ad image showing a medical claim?"
- **Checking images against rules**, like brand or compliance guidelines.
- **Zero-shot prototypes:** an idea can be tested in an hour, not a month of labelling.

## Where classic CV still wins

- **Real-time video** at high frame rates.
- **Precise measurement:** exact positions, sizes, counts.
- **Tracking** objects across frames.
- **Fixed, high-volume tasks** where a small trained detector is cheaper and more consistent.
- **Strict latency or offline** constraints.

## The hybrid that works

1. A fast detector or simple filter finds frames or regions of interest.
2. OpenCV crops, cleans and resizes them.
3. A VLM answers the open-ended question about that region.
4. Structured output and validation turn the answer into data.

## Evaluate carefully

VLMs can sound confident about details they didn't actually see. Test on your images, especially small text, counting and unusual angles, and keep a human in the loop for high-stakes decisions.

VLMs didn't replace computer vision engineers. They gave us a powerful new stage in the pipeline.
