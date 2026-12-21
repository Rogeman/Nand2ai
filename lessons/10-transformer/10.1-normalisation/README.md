# Lesson 10.1: Normalisation

**Turn in:** `RMSNorm.jack` in [`lessons/jack/`](../../jack/RMSNorm.jack).

## Background

**The drift problem.** Every layer multiplies its input by weight matrices. If those matrices make vectors a little bigger on average, ten layers make them much bigger; a little smaller, and they fade away. Gradients drift the same way on the way back. Early deep networks were notoriously hard to train because of this, and Q8.8 makes it worse: below about 0.004 a number is zero, and above 128 it saturates.

```
 without normalisation:     with normalisation:
 layer 1   |x| ≈ 1.0        layer 1   |x| ≈ 1.0
 layer 2   |x| ≈ 1.7        layer 2   |x| ≈ 1.0
 layer 3   |x| ≈ 2.9        layer 3   |x| ≈ 1.0
 ...       |x| → overflow   ...       |x| ≈ 1.0
```

**A family of fixes.** *Batch normalisation* (2015) rescaled each feature using statistics over a batch of examples; it made very deep image networks trainable but behaves awkwardly with sequences of varying length and batch size 1. *Layer normalisation* (2016) instead normalises each row on its own: subtract its mean, divide by its standard deviation, multiply by learned gains, add learned biases. That's what the original Transformer and GPT-2 use.

**RMSNorm.** Zhang and Sennrich (2019) noticed that the mean subtraction contributed little: dividing by the root mean square alone works about as well and is cheaper. Llama, Mistral, Gemma and most recent LLMs use RMSNorm. The learned gains g let the model undo the normalisation where it helps: if a feature should be large, its gain grows.

**Why an inverse square root instruction.** Normalisation needs 1/√x once per row, every layer, every token. Division and square roots are slow in hardware compared with multiply-adds, so accelerators provide fast approximate reciprocal and reciprocal-square-root units. Your `RSQRT` instruction from Modules 5 and 6 is that unit; the famous "fast inverse square root" trick from the Quake III source code solved the same problem in software for 3D graphics.

**Why bit-exact.** The recipe here fixes the order of every rounding so your Jack result matches the reference exactly. Real accelerators define such recipes too: normalisation is often computed in higher precision (here, the 32-bit sum) even when the matrices are in 8 or 16 bits, because the sum of squares is where precision is lost first.

**Pre-norm.** Your block normalises *before* each sub-layer (pre-norm), as GPT-2 and later models do. The original Transformer normalised after (post-norm), which turned out harder to train deep: pre-norm leaves the residual path from input to output untouched, a point that matters in lesson 10.3.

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
