# Lesson 9.4: The full head

**Turn in:** `Attention.forward` in [`lessons/jack/Attention.jack`](../../jack/Attention.jack).

## Background

**From scores to weights.** Scores can be any number, but to blend values we want weights that are positive and sum to 1: a probability distribution. Softmax (from Module 8) does exactly that: exponentiate, then divide by the sum. Bigger scores get exponentially more weight, but every allowed position gets some.

**The weighted average.** Row i of P·V is Σⱼ P[i][j]·vⱼ: each position receives a mix of the values of the positions it attends to. If P[3] = [0.1, 0.0, 0.7, 0.2], position 3's output is mostly v2, a little of v3 and v0, and nothing of v1. This is the whole point of attention: information moves between positions, and *the model decides where from*, based on content.

```
 P (weights)              V (values)        H = P·V
 [1.0  0    0  ]        [ v0 ]           [ v0                    ]
 [0.3  0.7  0  ]   ·    [ v1 ]    =      [ 0.3v0 + 0.7v1         ]
 [0.1  0.2  0.7]        [ v2 ]           [ 0.1v0 + 0.2v1 + 0.7v2 ]
```

**Why the output projection.** The blended values live in "value space". W_O maps them back into the model's main D-dimensional space so the result can be added to the input in the next module's residual connection. With several heads, W_O is also where their outputs get combined.

**Why masked entries are skipped, not exponentiated.** In floating point, a −∞ score becomes e^(−∞) = 0, cleanly. Q8.8 has no infinity, so softmax over a whole masked row could give the masked positions small non-zero weights. Taking the softmax only over the allowed prefix sidesteps the problem completely. Real low-precision kernels face the same issue and handle it similarly: rather than trusting a big negative number, they don't include masked positions at all.

**Numerical care in softmax.** Real implementations subtract the row's maximum before exponentiating: e^(s − max) is never larger than 1, so it can't overflow, and the result is mathematically the same. In Q8.8, where e^x overflows once x passes about 4.85, that trick matters even more.

**Memory discipline.** A forward pass creates several temporary tensors. With a heap of about 14,000 words and many forward calls, every one that isn't disposed is a leak that soon crashes the program. Real inference engines care about the same thing at a different scale: they plan activation buffers in advance and reuse them, because allocating GPU memory during inference is slow and fragmentation wastes it.

**Interpretability.** The matrix P is one of the few places you can look inside a Transformer and read something meaningful: which earlier tokens each position paid attention to. Visualizing attention patterns was one of the first tools for understanding what these models learn.

## The idea

The rest of the head is three steps:

1. **Weights.** Row i of the scores becomes a probability distribution over positions 0 … i: the softmax of its first i + 1 entries. The masked entries after them get weight exactly 0. Your `Tensor.softmax` works on whole tensors, so copy each prefix into a 1 × (i + 1) tensor, or add a helper to `Tensor` that does a row prefix.
2. **Mix.** H = weights · V. Row i is a weighted average of the values of positions 0 … i.
3. **Project.** out = H · W_O, back into the model's D-dimensional space.

```
forward(x):
    qkv(x)
    S = scores()
    P = causal softmax of S      (row i: softmax of S[i][0..i], then zeros)
    return (P · V) · W_O
```

Every product goes through `Tensor.matmul`, so the result is bit-exact with the reference whatever order you write the loops in. Dispose of the intermediate tensors (but not q, k and v, which stay in the fields): the model calls `forward` many times and the heap has about 14,000 words.

The test runs a 4-row and a 16-row input, plus a hidden one, through hidden weights.

## Test it

```
python3 -m grader 9.4
```
