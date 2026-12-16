---
title: "Backpropagation, the intuition I wish I'd had first"
date: 2026-12-16
tags: [neural-networks, machine-learning, explainer]
summary: "How a neural network learns, explained as blame being passed backwards through the layers."
---

Backpropagation is how every neural network learns, from a tiny classifier to the largest language model. The maths looks intimidating. The idea isn't.

## Start with a mistake

The network makes a prediction. It's wrong by some amount, measured by a **loss**. The question is: which of the network's millions of weights are responsible, and in which direction should each one change?

## Pass the blame backwards

Think of the network as a chain of small steps. The last layer produced the output, so it gets blamed first: if it had been a bit different, how much would the loss change?

Then that layer passes blame back to the layer before it, in proportion to how much each earlier part influenced it. And so on, back to the first layer.

That's backpropagation: **using the chain rule to work out, for every weight, how much the loss would change if that weight changed a little.** That quantity is the gradient.

## Then take a small step

Once every weight has a gradient, gradient descent nudges each weight a small amount in the direction that reduces the loss. The size of that nudge is the learning rate.

Repeat this for millions of examples, and the weights settle into values that make good predictions.

## Why it works so well

- It's **efficient**: one backward pass computes gradients for all weights at about the cost of a forward pass.
- It's **automatic**: frameworks like PyTorch compute gradients for you.
- It's **general**: it works for any network built from differentiable pieces.

## What goes wrong

- Learning rate too high: training bounces around or explodes.
- Too low: training crawls.
- Very deep networks: gradients can vanish or explode, which is why tricks like residual connections and normalisation exist.

Every time I tune a training run, I'm really managing how blame flows backwards.
