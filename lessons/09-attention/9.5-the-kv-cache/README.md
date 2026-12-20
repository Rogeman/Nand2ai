# Lesson 9.5: The KV cache

**Turn in:** `Attention.reset` and `Attention.step` in [`lessons/jack/Attention.jack`](../../jack/Attention.jack).

## The idea

When the model writes text it produces one character, appends it, and runs again. Running `forward` on the whole sequence each time repeats almost all the work: the keys and values of the earlier positions don't change, because of the mask. So keep them. The **KV cache** is the two tensors `kc` and `vc` made by `new()`, with `t` counting the filled rows.

```
step(x):                   x is one 1 × D row, the input at position t
    q, k, v = x·W_Q, x·W_K, x·W_V
    kc[t] = k;  vc[t] = v;  t = t + 1
    s = (q · kc[0..t)ᵀ) × 0.25          a 1 × t row, nothing to mask
    p = softmax(s)
    return (p · vc[0..t)) · W_O
```

`reset()` sets t back to 0 for a new sequence. The result of `step` at position t must be bit-identical to row t of `forward` on all rows so far. That works because every product sums the same exact terms (the masked weights are 0) and rounds once.

Per new character, `forward` costs about n² + n·D² multiplications for n positions; `step` costs about n + D². That's the saving every large language model relies on when it generates text.

The test feeds 16-row and hidden inputs one row at a time after a `reset()` and compares every step with the full forward pass.

## Test it

```
python3 -m grader 9.5
```
