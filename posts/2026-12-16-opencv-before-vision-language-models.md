---
title: "Why I still use OpenCV in front of vision-language models"
date: 2026-12-16
tags: [opencv, computer-vision, llm]
summary: "Multimodal LLMs can read images directly, but classic preprocessing still cuts cost, improves accuracy and protects privacy."
---

With models that can look at an image and answer questions, it's tempting to send every raw image straight to the model. I still put OpenCV in front. Here's why.

## 1. Cost

Large images cost more tokens. Resizing to the resolution the question actually needs, or cropping to the region of interest, cuts cost substantially without hurting answers.

## 2. Accuracy

Models do better when they see the right thing clearly:

- **Crop** to the relevant region, like the label on a product or the receipt on a table.
- **Deskew** documents photographed at an angle.
- **Fix contrast** on dark or washed-out photos.
- **Split** very large images into tiles when small details matter.

## 3. Privacy

Blur faces or licence plates before the image leaves your system, if they aren't needed for the task. A simple detector plus `cv2.GaussianBlur` is often enough.

## 4. Filtering

Not every frame needs a model call. Cheap checks first: is the image blurry (variance of the Laplacian)? Did anything change since the last frame (frame differencing)? Only send what's worth analysing.

## 5. Video

Video is many images. Sample keyframes when the scene changes instead of sending every frame. OpenCV makes scene-change detection cheap.

## The pattern

Classic computer vision handles the cheap, deterministic parts: cleaning, cropping, filtering. The multimodal model handles understanding. Together they're cheaper, faster and more accurate than either alone.

My research background in dehazing and re-identification taught me this early: fixing the input is often the best upgrade you can make to the model.
