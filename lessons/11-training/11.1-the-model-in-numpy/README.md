# Lesson 11.1: The model in NumPy

**Turn in:** `forward` (and `rms`) in [`lessons/python/model.py`](../../python/model.py).

## The idea

Write the module 10 model again, in floating point. It's the same diagram, and NumPy turns each Jack loop into one line:

```
rms(x, g) = x / sqrt(mean(x², per row) + 1/256) × g
x = tok[tokens] + pos[:n]
a = rms(x, g1);  q, k, v = a·wq, a·wk, a·wv
s = q·kᵀ / 4, with s[i][j] = -inf for j > i
h = x + softmax(s, per row) · v · wo
h = h + relu(rms(h, g2)·w1 + b1)·w2 + b2
logits = rms(h, gf) · tokᵀ
```

Two details differ from Q8.8, because float doesn't need the workarounds: the mask really is -∞ (`np.where` with `np.tril`), and softmax is the exact `exp(s - max) / sum`. The 1/256 inside the square root is the same + 1 that your Jack RMSNorm adds.

`forward(params, tokens)` returns an n × 32 array of logits. The test runs it on random weights and hidden token sequences and compares with the course's float reference to within 1e-5.

## Test it

```
python3 -m grader 11.1
```
