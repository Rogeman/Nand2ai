# Module 10: The transformer block

**Goal:** the complete model forward pass, reading weights from the weight ROM.

Module 9 gave you attention. A transformer block wraps it with three more ideas: normalisation, a small feed-forward network, and residual connections. Put an embedding in front and an output layer behind, and you have the same architecture as GPT, at a size where every number can be printed:

```
tokens ──▶ tok[t] + pos[i] ──▶ x
x ──▶ RMSNorm(g1) ──▶ Attention ──▶ (+x) ──▶ h
h ──▶ RMSNorm(g2) ──▶ FeedForward ──▶ (+h) ──▶ h'
h' ──▶ RMSNorm(gf) ──▶ × tokᵀ ──▶ 32 logits per position
```

| Lesson | You build | Turn in |
| --- | --- | --- |
| [10.1 Normalisation](10.1-normalisation/) | RMSNorm with `RSQRT` | `RMSNorm.jack` |
| [10.2 The feed-forward network](10.2-the-feed-forward-network/) | 16 → 64 → 16 with ReLU | `FeedForward.jack` |
| [10.3 The block](10.3-the-block/) | Residuals around both halves | `Block.jack` |
| [10.4 The model](10.4-the-model/) | Embedding, block, output, weights from the ROM | `Model.jack` |

The whole model has 3,968 parameters, all in the 4K-word weight ROM.

**You'll understand:** the architecture behind GPT-style models, at a size where every number can be printed.

Your classes go in [`lessons/jack/`](../jack/).
