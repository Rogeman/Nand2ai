# Lesson 11.4: Quantization

**Turn in:** `quantize` in [`lessons/python/quantize.py`](../../python/quantize.py).

## The idea

Hack-AI only knows Q8.8, so every weight has to become a multiple of 1/256 between −128 and +127.99. Rounding to the nearest step, and saturating at the ends, moves each weight by at most 1/512. Why doesn't that wreck the model? Because each output sums many products, and the rounding errors are small and point in random directions, so they mostly cancel. Check how big your trained weights are: any above 128 would saturate badly.

`quantize(params)` returns the same dict with each array of floats turned into Q8.8 words: integers from 0 to 65535, negative numbers in two's complement (−1.0 is 65280), exactly the bit patterns your Jack code reads.

**Passing:** the bit-exact Q8.8 model (the same arithmetic your Jack model does, with the lookup-table exp, recip and rsqrt) is run with your quantized weights on the held-out names. Its loss must be within **0.05** of your float model's, and below 2.25. If it isn't, the usual fix is **quantization-aware fine-tuning**: train for a few hundred more steps, rounding the weights to Q8.8 in the forward pass but updating the float copies, then save those weights as `weights.npz`.

## Test it

```
python3 -m grader 11.4
```
