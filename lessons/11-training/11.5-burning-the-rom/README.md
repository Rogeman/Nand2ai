# Lesson 11.5: Burning the ROM

**Turn in:** `romgen.py` and the `weights.rom` it writes, in [`lessons/python/`](../../python/).

## The idea

A model file is just numbers in an agreed order. The order here is the one your `Model.jack` reads (lesson 10.4): tok at 0, pos at 512, g1 at 768, wq 784, wk 1040, wv 1296, wo 1552, g2 1808, w1 1824, b1 2848, w2 2912, b2 3936, gf 3952, every matrix row by row, 3,968 words in all.

`rom_words(q)` lays out the quantized parameters as a list of 3,968 ints. Running `romgen.py` loads `weights.npz`, quantizes it with your `quantize`, and writes `weights.rom`: one word per line as 16 binary digits, the same format as a `.hack` file. In module 12 this file becomes the contents of Hack-AI's `WeightROM`.

The grader checks both `rom_words` and `weights.rom` word by word against your quantized weights, and names the first parameter that's out of place.

## Test it

```
python3 romgen.py
python3 -m grader 11.5
```
