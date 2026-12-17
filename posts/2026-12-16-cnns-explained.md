---
title: "Convolutional neural networks, explained through what each layer sees"
date: 2026-12-10
tags: [neural-networks, computer-vision, explainer]
summary: "CNNs learn to see by stacking simple pattern detectors. Here's the intuition behind the architecture that made modern computer vision work."
---

Before transformers took over language, convolutional neural networks (CNNs) transformed computer vision. They're still everywhere: in detectors, segmentation models and on-device vision. My research on re-identification and dehazing was built on them.

## The core idea: a small sliding filter

A convolution is a small grid of weights, say 3 by 3, that slides across an image. At each position it multiplies and sums the pixels underneath, producing one number. The result is a new image, a feature map, that's bright wherever the filter's pattern appears.

A filter might learn to detect a vertical edge, a colour change or a corner. The network learns many filters, and it learns what they should detect from data.

## Layers build on layers

- **Early layers** detect edges and simple textures.
- **Middle layers** combine those into shapes and parts: an eye, a wheel, a letter.
- **Deep layers** respond to whole objects and concepts.

Between layers, pooling or strided convolutions shrink the feature maps, so deeper layers see larger areas of the image.

## Why it works so well for images

- **Weight sharing:** the same filter is used everywhere, so the model needs far fewer parameters than a fully connected network.
- **Locality:** nearby pixels matter most, which matches how images work.
- **Translation tolerance:** a cat is a cat wherever it appears.

## CNNs today

Vision transformers now lead many benchmarks, and hybrids are common. But CNNs remain fast, efficient and excellent on smaller datasets and edge devices. Architectures like U-Net, which I used for dehazing, are still the backbone of a lot of segmentation and image-restoration work.

Understanding CNNs is still the best first step into computer vision.
