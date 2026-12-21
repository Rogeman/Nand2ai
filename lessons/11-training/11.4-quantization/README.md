# Lesson 11.4: Quantization

**Turn in:** `quantize` in [`lessons/python/quantize.py`](../../python/quantize.py).

## Background

**What quantization is.** Quantization stores numbers with fewer bits. Your model goes from 64-bit floats to 16-bit fixed point, a 4× saving. Real deployments go much further: LLMs are routinely served in 8-bit (INT8 or FP8) and run on laptops in 4-bit (the GGUF and GPTQ formats, for example), and research models go down to 2 bits or even ternary weights (−1, 0, +1).

**Why it matters.** Running an LLM is usually limited by how fast weights move from memory, not by arithmetic (remember the decode phase in lesson 9.5). Half the bits means half the bytes moved, so roughly twice the speed, and it lets a model fit on a smaller, cheaper device. Integer multipliers are also much smaller and use less power than floating-point ones, which is why chips like Google's first TPU were built around 8-bit integer arithmetic.

**Why it works.** Each rounding error is tiny (at most half a step) and, across thousands of weights, errors are about as often positive as negative. In a dot product of D terms, random errors grow only like √D while the signal grows like D, so the relative error shrinks. Neural networks are also trained to be robust to noise, which helps.

```
 float weights:   0.3127  -1.0841   0.0049   2.7713
 × 256, round:      80     -278       1       709
 Q8.8 value:      0.3125  -1.0859   0.0039   2.7695
 error:          -0.0002  -0.0018  -0.0010  -0.0018   (all ≤ 1/512)
```

**Where it breaks.** Problems come from range, not resolution. A few large *outlier* values force a coarse scale, or saturate if the format can't hold them. In LLMs, certain activation channels are famously huge, and techniques like LLM.int8() and SmoothQuant exist just to handle them. Fixed Q8.8 has a single scale for everything; real schemes choose a scale per tensor, per channel or per small block of weights to fit each part's range.

**Quantization-aware training.** If rounding after training costs too much accuracy, you can let the model *experience* rounding during training: round the weights in the forward pass but update float copies. Since rounding has no useful derivative, the gradient is passed straight through as if rounding weren't there (the *straight-through estimator*). The model learns weights that sit well on the grid.

**Two's complement, again.** The words you produce are the same 16-bit patterns the Hack ALU handles: a Q8.8 number is just a signed integer with an implied binary point eight places from the right.

## The idea

Hack-AI only knows Q8.8, so every weight has to become a multiple of 1/256 between −128 and +127.99. Rounding to the nearest step, and saturating at the ends, moves each weight by at most 1/512. Why doesn't that wreck the model? Because each output sums many products, and the rounding errors are small and point in random directions, so they mostly cancel. Check how big your trained weights are: any above 128 would saturate badly.

`quantize(params)` returns the same dict with each array of floats turned into Q8.8 words: integers from 0 to 65535, negative numbers in two's complement (−1.0 is 65280), exactly the bit patterns your Jack code reads.

**Passing:** the bit-exact Q8.8 model (the same arithmetic your Jack model does, with the lookup-table exp, recip and rsqrt) is run with your quantized weights on the held-out names. Its loss must be within **0.05** of your float model's, and below 2.25. If it isn't, the usual fix is **quantization-aware fine-tuning**: train for a few hundred more steps, rounding the weights to Q8.8 in the forward pass but updating the float copies, then save those weights as `weights.npz`.

## Test it

```
python3 -m grader 11.4
```
