---
title: "Why MSE Produces Blurry Restorations: Building a Better U-Net Loss"
date: 2027-01-02
tags: [computer-vision, deep-learning, pytorch]
summary: "Pixel-wise MSE drives image restoration models toward bland averages. Here is how combining L1 and SSIM sharpens U-Net outputs."
---

When training an encoder-decoder network like a U-Net for image-to-image tasks—whether it is haze removal, denoising, or artifact suppression—the default impulse is often to reach for Mean Squared Error (MSE or L2 loss). It converges quickly, computes efficiently, and has smooth gradients.

Then you run inference on your validation set. The global color balance looks roughly correct, but fine textures, crisp object contours, and high-frequency edges are smeared out. The restored image looks like an over-smoothed watercolor.

This is not a defect in the U-Net architecture or its skip connections. It is a mathematical consequence of optimizing pixel-level Euclidean distance on multimodal distributions.

## The regression-to-the-mean trap

MSE penalizes errors quadratically:

$$\mathcal{L}_{MSE} = \frac{1}{N} \sum (y_{pred} - y_{true})^2$$

Because large deviations receive punishingly high gradients, the network seeks an optimal point that minimizes extreme mistakes across all training targets. If a hazy patch could plausibly reconstruct into several high-frequency textures depending on depth and lighting, the safest statistical strategy under an L2 penalty is to predict the pixel-wise mean of those possibilities.

The mean of multiple sharp, misaligned signals is a blurred signal.

Switching from MSE to L1 loss (Mean Absolute Error) is the first corrective step. Because L1 penalizes errors linearly rather than quadratically, it treats outliers with less panic. The network is less incentivized to sacrifice crisp edges merely to hedge against a rare extreme pixel difference. L1 preserves sharper edges than L2, but it still evaluates each pixel in total isolation from its spatial neighbors.

Human visual perception does not evaluate an image pixel by pixel. We evaluate local contrast, edge alignment, and structural cohesion. A reconstructed patch can have identical L1 distance to the target while looking completely unnatural if the spatial gradients within that patch are distorted.

## Incorporating structural similarity

To force the U-Net to respect spatial dependencies, you need an objective that looks at neighborhood statistics. This is where Structural Similarity (SSIM) becomes practical.

SSIM evaluates two image patches $x$ and $y$ across three distinct dimensions:
1. **Luminance:** Comparing local mean intensities ($\mu_x$ and $\mu_y$).
2. **Contrast:** Comparing local standard deviations ($\sigma_x$ and $\sigma_y$).
3. **Structure:** Comparing the normalized cross-correlation between the patches.

The resulting metric ranges from -1 to 1, where 1 indicates identical local structure. Because deep learning frameworks minimize loss functions, we formulate the loss as:

$$\mathcal{L}_{SSIM} = 1 - \text{SSIM}(x, y)$$

Unlike global metrics, SSIM is computed locally using a sliding window (typically an 11x11 Gaussian kernel). This gives the gradients a strong spatial bias. If a restored edge shifts slightly or loses local variance, the structural component of SSIM drops sharply, generating error signals that penalize flat, smoothed surfaces.

## Building a compound loss

SSIM alone is not a silver bullet. While it excels at preserving contrast and high-frequency boundaries, it is insensitive to uniform shifts in color and luminance over large areas. An image that is uniformly shifted by a slight hue or brightness offset can still score high on SSIM if the internal patch contrast matches.

The practical solution is a compound loss function that combines L1 for low-frequency color and global luminance fidelity with SSIM for local structural sharpness:

$$\mathcal{L} = \alpha \cdot \mathcal{L}_{L1} + (1 - \alpha) \cdot \mathcal{L}_{SSIM}$$

A weight of $\alpha = 0.8$ or $0.85$ works well across many restoration tasks because raw L1 values typically sit in a different dynamic range than $1 - \text{SSIM}$.

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class CompoundL1SSIMLoss(nn.Module):
    def __init__(self, alpha: float = 0.8, window_size: int = 11, channel: int = 3):
        super().__init__()
        self.alpha = alpha
        self.window_size = window_size
        self.channel = channel
        self.l1 = nn.L1Loss()
        self.register_buffer("kernel", self._create_gaussian_window(window_size, channel))

    def _create_gaussian_window(self, size: int, channel: int) -> torch.Tensor:
        coords = torch.arange(size, dtype=torch.float32) - size // 2
        g = torch.exp(-(coords ** 2) / (2 * 1.5 ** 2))
        g = g / g.sum()
        window_1d = g.unsqueeze(1)
        window_2d = window_1d.mm(window_1d.t()).unsqueeze(0).unsqueeze(0)
        return window_2d.repeat(channel, 1, 1, 1)

    def forward(self, pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        l1_loss = self.l1(pred, target)

        c1 = 0.01 ** 2
        c2 = 0.03 ** 2

        mu_x = F.conv2d(pred, self.kernel, padding=self.window_size // 2, groups=self.channel)
        mu_y = F.conv2d(target, self.kernel, padding=self.window_size // 2, groups=self.channel)

        mu_x_sq = mu_x.pow(2)
        mu_y_sq = mu_y.pow(2)
        mu_xy = mu_x * mu_y

        sigma_x_sq = F.conv2d(pred * pred, self.kernel, padding=self.window_size // 2, groups=self.channel) - mu_x_sq
        sigma_y_sq = F.conv2d(target * target, self.kernel, padding=self.window_size // 2, groups=self.channel) - mu_y_sq
        sigma_xy = F.conv2d(pred * target, self.kernel, padding=self.window_size // 2, groups=self.channel) - mu_xy

        ssim_map = ((2 * mu_xy + c1) * (2 * sigma_xy + c2)) / \
                   ((mu_x_sq + mu_y_sq + c1) * (sigma_x_sq + sigma_y_sq + c2))
        
        ssim_loss = torch.clamp((1.0 - ssim_map.mean()) / 2.0, 0.0, 1.0)
        return self.alpha * l1_loss + (1.0 - self.alpha) * ssim_loss
```

## Two production considerations

When implementing this compound loss, keep two operational details in mind:

First, maintain explicit input ranges. The stability constants ($C_1 = 0.01^2$ and $C_2 = 0.03^2$) assume pixel values are strictly normalized in the range $[0, 1]$. If your data loader yields values in $[-1, 1]$ or raw integers $[0, 255]$, these constants lose their damping power, causing instability near flat zero regions or blowing up structural gradients.

Second, evaluate boundary padding. Using reflective or standard zero-padding inside the 2D depthwise convolution prevents boundary artifacts from leaking into the gradient updates near image perimeters. Zero-padding can artificially inflate contrast loss near image borders, so mirror padding (`padding_mode='reflect'`) is generally preferable for high-resolution restoration pipelines.

Before moving to heavier perceptual losses or generative discriminators that introduce training instabilities, replacing MSE with a calibrated L1 plus SSIM objective is almost always the highest-leverage first step.
