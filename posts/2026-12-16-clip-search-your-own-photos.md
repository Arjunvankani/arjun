---
title: "Searching your own photo folders by describing them"
date: 2026-12-16
tags: [computer-vision, experiment, embeddings]
summary: "How a small CLIP-based tool lets you type “red bike near a lake” and find the photo, with no labels or tags."
---

I have thousands of photos and no tags. Finding "that one with the red bike near the lake" meant scrolling for minutes. So I built a small semantic image search on top of CLIP.

## How it works

CLIP embeds images and text into the same vector space. A photo of a red bike and the sentence "a red bike" end up close together.

1. **Index:** walk a folder, embed every image once, store the vectors and file paths.
2. **Search:** embed the user's text query, find the images with the most similar vectors, show the top results.

That's it. No labels, no training.

## Things that made it better

- **Cache embeddings** by file hash, so re-indexing only processes new or changed photos.
- **Prompt phrasing matters.** "A photo of a red bike near a lake" often works better than "red bike lake". CLIP was trained on captions, so caption-like queries help.
- **Show scores.** Displaying similarity helps users understand why a result appeared and refine the query.
- **Image-to-image search** comes for free: embed a photo, find similar photos.

## Where it struggles

Counting ("three people"), reading small text in images, and very specific identities. CLIP is great at the general idea of a scene, weaker at precise details.

## Why I like this project

It's a clear example of what embeddings really are: a way to compare things that don't look comparable, like words and pictures. Once that idea clicks, you start seeing uses for it everywhere.
