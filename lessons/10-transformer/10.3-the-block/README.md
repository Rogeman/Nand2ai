# Lesson 10.3: The block

**Turn in:** `Block.jack` in [`lessons/jack/`](../../jack/Block.jack).

## Background

**The residual connection.** He et al.'s ResNet (2015) made a simple change that let networks grow from about 20 layers to over 100: instead of y = f(x), compute y = x + f(x). Each layer now learns a *correction* to its input rather than a whole new representation. If a layer has nothing useful to add, it can learn f ≈ 0 and pass x through unchanged, so adding layers can never make things much worse.

**The gradient highway.** In the backward pass, the derivative of x + f(x) with respect to x is 1 + f′(x). That "1" means the gradient from the loss reaches early layers directly, without being multiplied by every layer's weights on the way. That's the same additive rule from Module 8, put to work. Without it, gradients in deep stacks shrink or explode, the *vanishing gradient* problem that held deep learning back for years.

**The residual stream.** A useful way to picture a Transformer is a single "stream" of vectors flowing from the embedding to the output. Each sub-layer reads from the stream (through its normalisation), computes something, and *adds* its result back in:

```
 x ──────────────(+)────────────────(+)────► out
        │         ▲         │         ▲
        ▼         │         ▼         │
     RMSNorm → Attention  RMSNorm → FeedForward
```

Attention adds information gathered from other positions; the FFN adds features computed locally. Interpretability research uses this picture heavily: you can ask what each layer wrote into the stream.

**Stacking blocks.** Your model has one block. Real models stack many identical blocks with different weights: GPT-2 small has 12, GPT-3 has 96, and large current models around 60 to 120. Because each block reads and writes the same D-dimensional stream, adding depth is literally a loop over blocks. The KV cache then holds keys and values for every layer.

**Why the zero-W_O test is meaningful.** If the attention's output projection is all zeros, attention contributes nothing to the stream, and the block reduces to x plus the FFN path. Real training sometimes initialises the last projection of each sub-layer near zero for exactly this reason: every block starts as (almost) the identity, and training grows the corrections from there.

## The idea

A transformer block is two sub-layers, each normalised on the way in and **added back** to its input on the way out:

```
h   = x + att.forward(RMSNorm.apply(x, g1))
out = h + ff.forward(RMSNorm.apply(h, g2))
```

The additions are the residual connections. Each sub-layer only has to learn a small correction to what's already there, and in training the gradient flows straight through the + to earlier layers. That's why deep transformers can be trained at all.

`step(x)` does the same for one new row, with `att.step` instead of `att.forward`. Normalisation and the feed-forward network work row by row, so step t is again bit-identical to row t of `forward`. `reset()` resets the attention's cache.

The tests run the block whole and step by step. One test sets W_O to zero, so attention adds nothing: the output must then be exactly x + ff(RMSNorm(x)), which checks the residual path on its own.

## Test it

```
python3 -m grader 10.3
```
