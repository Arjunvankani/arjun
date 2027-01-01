---
title: "LoRA under the hood: why low-rank decomposition works"
date: 2027-01-01
tags: [machine-learning, fine-tuning, llm]
summary: "A practical look at Low-Rank Adaptation (LoRA), how weight decomposition avoids tuning billions of parameters, and why rank choice matters."
---

When engineers talk about fine-tuning a large language model, the default mental picture is updating every weight in the network. If you take an open 8B parameter model stored in 16-bit precision, the raw weights take up around 16 GB of memory. 

Full fine-tuning, however, requires much more than 16 GB. You have to store activations, parameter gradients, and optimizer states. An optimizer like Adam tracks both first and second moments for every single float, easily demanding 60 GB to 80 GB of VRAM. For most engineering teams, spending that kind of compute just to teach a model a structured output format or specialized domain terminology is impractical.

Low-Rank Adaptation (LoRA) solves this by changing how we represent updates. Instead of modifying the original matrix directly, it freezes the base model and tracks updates using two tiny matrices. Here is what is actually happening mathematically under the hood.

## The low-rank hypothesis

A standard linear layer in an LLM projects an input vector $x$ to an output vector $h$ through matrix multiplication:

$$h = x W_0$$

If the layer has an input dimension of $d = 4096$ and an output dimension of $k = 4096$, the weight matrix $W_0$ holds roughly 16.8 million parameters ($4096 \times 4096$).

During full fine-tuning, backpropagation calculates an update matrix $\Delta W$ of the exact same shape ($4096 \times 4096$). The updated forward pass becomes:

$$h = x (W_0 + \Delta W)$$

The core insight behind LoRA—stemming from intrinsic dimensionality research—is that the task-specific update matrix $\Delta W$ has a very low "intrinsic rank." 

In linear algebra, the rank of a matrix measures the number of linearly independent columns or rows it contains. It represents the true degrees of freedom in that matrix. Even though $\Delta W$ lives in a massive 16.8-million-parameter space, the actual adaptation information required for a downstream task lives in a much lower-dimensional subspace. Most of those degrees of freedom are redundant.

## Matrix decomposition in practice

Because $\Delta W$ has a low intrinsic rank, we can factorize it into two smaller matrices, $B$ and $A$:

$$\Delta W = B \cdot A$$

If our base layer dimension is $d \times k$ ($4096 \times 4096$), we introduce a hyperparameter called rank ($r$). We break the update down into:
- Matrix $A$ with dimensions $d \times r$ ($4096 \times r$)
- Matrix $B$ with dimensions $r \times k$ ($r \times 4096$)

```python
import torch
import torch.nn as nn

class LoRALinear(nn.Module):
    def __init__(self, base_layer: nn.Linear, r: int = 8, lora_alpha: float = 16.0):
        super().__init__()
        self.base_layer = base_layer
        self.base_layer.weight.requires_grad = False  # Freeze base weights
        
        self.r = r
        self.scaling = lora_alpha / r
        
        # B is initialized to zeros, A is initialized with random Gaussian
        self.lora_A = nn.Parameter(torch.randn(r, base_layer.in_features) * (1 / r))
        self.lora_B = nn.Parameter(torch.zeros(base_layer.out_features, r))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        base_out = self.base_layer(x)
        lora_out = (x @ self.lora_A.T @ self.lora_B.T) * self.scaling
        return base_out + lora_out
```

Let's look at the parameter math when $r = 8$:
- Matrix $A$: $4096 \times 8 = 32,768$ parameters.
- Matrix $B$: $8 \times 4096 = 32,768$ parameters.
- Total trainable parameters: $65,536$.

Instead of updating 16,777,216 values in $\Delta W$, we optimize 65,536 values. That is a 99.6% reduction in parameters for that layer. Because base matrix $W_0$ is frozen, we do not store optimizer states or gradients for its 16.8 million weights.

Notice the initialization in the code: $B$ is set to all zeros, while $A$ uses random Gaussian noise. At step zero of training, $B \cdot A$ equals zero. The model begins fine-tuning behaving identically to the pre-trained base model, avoiding initial instability.

## What the alpha parameter actually does

You will almost always see an `alpha` hyperparameter alongside rank $r$. The update is scaled by a constant factor:

$$\Delta W = \frac{\alpha}{r} (B \cdot A)$$

Alpha acts as a scaling constant for the adapter's influence. When you adjust the rank $r$ during experiments (say, testing $r = 8$ versus $r = 16$), keeping $\alpha$ fixed keeps the learning scale relatively consistent. A standard rule of thumb is setting $\alpha = 2 \times r$ or $\alpha = r$.

## Zero latency overhead at inference

In agent workflows and low-latency serving, running extra parallel operations for every attention head adds compute overhead. LoRA handles this cleanly.

Because matrix multiplication is distributive, you do not have to compute $x W_0$ and $x (B A)$ separately at runtime:

$$x W_0 + x (B \cdot A) = x (W_0 + B \cdot A)$$

Before deploying to production, you can calculate $W_{\text{merged}} = W_0 + \frac{\alpha}{r}(B \cdot A)$ once and overwrite the original base weights in memory. The resulting checkpoint operates at the exact same latency and memory footprint as the un-adapted base model.

If you are running multi-tenant infrastructure where different users need different fine-tunes, you keep the base weights frozen in VRAM and swap the lightweight $A$ and $B$ adapter weights in and out of memory per request.

## How to choose rank

A common mistake is assuming larger rank values always produce better models. In practice, $r = 8$ or $r = 16$ is sufficient for task formatting, tool calling adherence, and style adaptation. 

Increasing rank to 32 or 64 gives the model more parameter capacity, which is useful when teaching entirely new domain vocabularies or intricate reasoning steps. However, pushing rank higher also increases the risk of overfitting on smaller datasets and increases adapter storage size. Start with $r = 8$, tune learning rate and data quality first, and only increase rank when validation loss shows the model lacks capacity to capture the task.
