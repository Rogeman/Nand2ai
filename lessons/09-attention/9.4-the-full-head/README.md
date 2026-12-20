# Lesson 9.4: The full head

**Turn in:** `Attention.forward` in [`lessons/jack/Attention.jack`](../../jack/Attention.jack).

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
