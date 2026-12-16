---
title: "OpenCV 5 is out: a new DNN engine, LLM support and what breaks"
date: 2026-12-16
tags: [opencv, computer-vision, news]
summary: "The first major OpenCV release since 2018 rewrites the deep learning engine and drops old APIs. What matters if you ship vision code."
---

OpenCV 5.0 arrived in June 2026, the library's first major version since OpenCV 4 in 2018, and the 5.1 release followed in November. If you've used OpenCV mainly for image processing while running models elsewhere, this release is worth a fresh look.

## The headline: a rewritten DNN engine

OpenCV 5 ships a new graph-based deep learning engine. The big number from the release coverage is ONNX operator support: the old engine covered roughly a fifth of ONNX operators, while the new one covers most of them. In practice, many detection, segmentation, transformer and vision-language models can now run inside OpenCV without a separate inference runtime.

Release coverage also highlights built-in support for running language and vision-language models, and performance that the OpenCV team says is competitive with ONNX Runtime on standard vision models.

## What breaks

This is a real major version:

- The **legacy C API is removed**.
- **C++17** is now the baseline.
- Python 2 support is gone.
- Some modules moved to `opencv_contrib`.
- At release, the new engine was **CPU-only**, so GPU users should check before migrating.

## What I'd do

1. **New projects:** start on OpenCV 5.
2. **Existing projects:** read the 4-to-5 migration guide, then test your pipeline on a branch. Most Python code using common functions should move with small changes.
3. **Edge deployments:** this is the interesting part. One library for preprocessing *and* inference means smaller images and fewer dependencies on devices.

For years, the pattern was OpenCV for pixels and something else for models. OpenCV 5 is a serious attempt to be both.

Sources: [OpenCV 5 overview](https://opencv.org/opencv-5/), [OpenCV releases on GitHub](https://github.com/opencv/opencv/releases)
