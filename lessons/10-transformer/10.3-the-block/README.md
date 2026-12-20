# Lesson 10.3: The block

**Turn in:** `Block.jack` in [`lessons/jack/`](../../jack/Block.jack).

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
