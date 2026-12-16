---
title: "Fixing the image before recognising the person"
date: 2026-12-16
tags: [computer-vision, research]
summary: "In hazy weather, re-identification accuracy drops. A U-Net dehazing step in front of the model helped, and taught me about pipeline design."
---

Surveillance cameras don't get studio lighting. Fog, smog and haze wash out colours and details, and re-identification models trained on clear images struggle.

Part of my research looked at a simple question: if we clean up the image first, does recognition get better?

## The approach

We trained a U-Net to remove haze: input a hazy image, output a clearer one. Then we fed the dehazed image into the re-identification pipeline.

We compared against several established dehazing methods across light and heavy haze conditions. In our comparison, the U-Net approach did better at restoring the details that mattered for recognising people.

## What I took from it

**Preprocessing is a real lever.** It's tempting to keep making the main model bigger. Sometimes the better move is fixing the input. In LLM systems, the equivalent is cleaning documents, fixing OCR errors, or normalising user input before the model sees it.

**Evaluate the whole pipeline.** A dehazing model can produce images that look nicer to humans but don't help recognition. What matters is the end metric, not the intermediate one. Same with RAG: a chunking strategy that looks tidy but retrieves worse is worse.

**Conditions change.** Light haze and heavy haze behaved differently. Testing only one condition would have given a misleading picture. In production AI, that means testing across user types, languages and data quality, not only the happy path.

This work became a book chapter, and it shaped how I design systems: look at every stage, measure end to end, and don't assume the model is the only thing worth improving.
