# Lesson 7.6: Row operations

**Turn in:** `Tensor.softmax` and `Tensor.argmax` in [`lessons/jack/Tensor.jack`](../../jack/Tensor.jack).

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
