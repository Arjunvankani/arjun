---
title: "Zero-shot, few-shot or chain-of-thought? What 200 Yelp reviews told me"
date: 2026-12-16
tags: [experiment, evals, prompt-engineering]
summary: "I compared four prompting strategies on the same review-rating task. The winner depended on what I measured."
---

For a small study, I took 200 Yelp reviews and asked a model to predict the star rating using four prompting styles: zero-shot, few-shot, chain-of-thought, and an aspect-based prompt that first scores food, service and price separately.

I measured three things: exact accuracy, how far off the wrong answers were, and how often the output was valid (a single number in the requested format).

## What I learned

**Valid output matters more than people think.** Some strategies produced better reasoning but more answers that my parser couldn't read. In production, an invalid answer is a failed request, however clever the reasoning.

**Few-shot helped calibration.** With examples, the model's sense of what a "3" means lined up better with how reviewers actually use the scale. Zero-shot tended to be more extreme.

**Chain-of-thought helped with mixed reviews.** "Great food, terrible service" is where reasoning first, then answering, paid off. On clearly positive or negative reviews, it mostly added tokens.

**Aspect-based prompts were the most explainable.** Breaking the review into food, service and price gave an answer you could show a user and defend, even when the final number wasn't more accurate.

## The bigger lesson

"Which prompt is best?" has no answer without "best at what?". If you need valid JSON at scale, optimise for format reliability. If you need explanations, aspect-based structure wins. If you need raw accuracy on ambiguous cases, give the model room to think.

Decide what you're measuring before you start comparing. Otherwise you'll pick the prompt that wins the metric you happened to look at.
