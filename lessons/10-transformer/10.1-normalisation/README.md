# Lesson 10.1: Normalisation

**Turn in:** `RMSNorm.jack` in [`lessons/jack/`](../../jack/RMSNorm.jack).

## The idea

As a vector passes through the layers, its size drifts: some rows end up tiny, others huge. In Q8.8 that's fatal, because small numbers lose all their precision and big ones saturate. Normalisation rescales every row to a standard size before each half of the block. RMSNorm (used by LLaMA and most recent models) divides by the root mean square and multiplies by learned gains g:

```
y[j] = x[j] / sqrt(mean of x²) × g[j]
```

On Hack-AI, the division is a multiplication by `RSQRT`, and the bit-exact recipe is:

1. **Mean square.** Sum x[j]·x[j] exactly in 32 bits (each product is Q16.16), shift the sum right by log₂ n (n is a power of two: 16 in the model), and round once to Q8.8 the way the MXU does (add 0x80, keep bits 8 to 23, saturate). Your 32-bit accumulator from lesson 7.4 does most of this.
2. **Inverse root.** r = `Fixed.rsqrt(ms + 1)`. The + 1 (that is, 1/256) keeps an all-zero row from asking for 1/√0; cap it at 32767.
3. **Scale.** y[j] = `Fixed.mul(Fixed.mul(x[j], r), g[0][j])`, in that order.

`RMSNorm.apply(x, g)` normalises every row of x and returns a new tensor. g is a 1 × n tensor.

The tests are bit-exact on hidden rows, including near-zero rows (where the + 1 matters), huge ones, and rows of 1, 2, 4, 8 and 16 numbers.

## Test it

```
python3 -m grader 10.1
```
