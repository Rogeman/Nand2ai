# Lesson 7.6: Row operations

**Turn in:** `Tensor.softmax` and `Tensor.argmax` in [`lessons/jack/Tensor.jack`](../../jack/Tensor.jack).

## Background

**Row-wise operations.** Matrix products work on whole matrices, but some of the most important operations in a neural network work on one row at a time: softmax turns each row of scores into probabilities, argmax finds the winner in each row, normalisation (Module 10) rescales each row. They're cheap compared with matrix products, but they're everywhere, and they need care because they involve exponentials, divisions and comparisons.

**Softmax, step by step.** The five steps in this lesson are exactly what every production softmax does:

```
 scores  x:   0     1     2    −1
 − max:      −2    −1     0    −3        (now every exponent ≤ 0)
 exp:        0.13  0.36  1.0   0.05
 sum s = 1.55,   r = 1/s = 0.64
 p = e · r:  0.09  0.23  0.64  0.03      (sums to ≈ 1)
```

Subtracting the maximum keeps the exponentials in range (lesson 3.2). Computing one reciprocal and multiplying is cheaper than dividing every element (lesson 3.3). GPU libraries implement softmax this way, and fast attention kernels like *FlashAttention* use a clever "online" version that keeps a running maximum and rescales as they go, so that softmax can be computed in tiles without ever storing the whole row.

**Saturation, again.** The subtraction x − max can underflow in Q8.8 when the scores are far apart, and a wrapped result would turn a hopeless candidate into the favourite. This is the same lesson as saturating multiplication in Module 1: in numerical code, overflow must go in the right direction.

**Argmax and ties.** Argmax picks the single most likely option; it's how *greedy decoding* chooses the next character (Module 12). The tie-breaking rule (first one wins) seems trivial, but bit-exact agreement with a reference requires every such rule to be specified. Real libraries document theirs: NumPy's `argmax` also returns the first occurrence.

**Probabilities in fixed point.** The probabilities you compute won't add up to exactly 1, and they differ from floating point in the third decimal. For choosing the next character that's harmless. Real low-precision inference makes the same compromise, and it works because what matters is which options are likely, not the exact digits.

## The idea

A language model ends with a row of scores, one per symbol. `argmax` picks the best symbol; `softmax` turns the scores into probabilities. Attention (Module 9) uses softmax on every row of its score matrix.

**`softmax()`** returns a new tensor, row by row, computed exactly like this:

1. m = the row's largest element.
2. eⱼ = `Fixed.exp`(xⱼ − m) for every element. The subtraction **saturates**: if xⱼ − m is below −128.0 (it can be, e.g. −128 − 127), use −32768. In 16 bits it would wrap around to a positive number instead, so detect that case.
3. s = Σ eⱼ (plain 16-bit `+`).
4. r = `Fixed.recip`(s).
5. pⱼ = `Fixed.mul`(eⱼ, r).

The maximum element gives e = exp(0) = 1.0, so s ≥ 1.0 and `recip` is in its range. This is why lesson 3.2 made `ExpLUT` return exactly 1.0 at 0.

Example: the row (0, 1, 2, −1) gives e = (0.13, 0.36, 1.0, 0.05) in Q8.8, s = 1.55, and p = (0.086, 0.234, 0.641, 0.031). In floating point the answer is (0.087, 0.237, 0.644, 0.032): close, and bit-exact with the course reference, which is what's graded.

**`argmax(i)`** returns the column of the largest element of row i; on a tie, the first one.

Hidden tests include rows where every element is equal, and rows of very negative numbers.

## Test it

```
python3 -m grader 7.6
```
