# Lesson 11.5: Burning the ROM

**Turn in:** `romgen.py` and the `weights.rom` it writes, in [`lessons/python/`](../../python/).

## Background

**A model is a file of numbers.** Strip away the code and a trained model is just its weights in an agreed order. GPT-2's release was a few files of floats; Llama's weights are a few dozen gigabytes in `.safetensors` files. Each format records the same things your layout does: which tensor, what shape, what number type and where it starts. If the writer and the reader disagree about any of those, the model still runs and produces nonsense, with no error message. That's why the address table in lesson 10.4 is called a contract.

**Row-major order.** Storing a matrix "row by row" means element [i][j] of an R × C matrix sits at base + i·C + j. NumPy, C and your Jack `Tensor` all use row-major order; Fortran and some GPU libraries use column-major, and mixing them up silently transposes every matrix. Model converters spend much of their effort on exactly such details.

```
 wq (16 × 16) at 784:
   784 ... 799   row 0
   800 ... 815   row 1
   ...
  1024 ... 1039  row 15
 next tensor (wk) starts at 1040
```

**Burning weights into hardware.** In Module 12 this file becomes the contents of a ROM chip in your computer. That's not just a teaching device: some real AI chips hard-wire or store the whole model on the chip, avoiding external memory entirely. Ordinary accelerators load weights into on-chip SRAM or HBM at start-up, but the principle is the same: the weights are data, sitting at addresses the program knows.

**Why the text format.** One 16-digit binary word per line is the same format as a `.hack` program file, so the same tools that load programs into Hack's instruction ROM can load weights. Real formats are binary for size and speed (a 4-bit 70-billion-parameter model is still about 35 GB), but the idea is identical.

**Checking word by word.** A single misplaced tensor, or a row-major/column-major mix-up, produces a model that runs but writes gibberish, which is hard to debug from the output. Comparing every word against the expected layout and naming the first wrong parameter is how the grader turns a silent failure into a clear one. Real model loaders do the same with checksums and shape checks.

**End of the pipeline.** With this lesson, the whole path from data to deployable artefact is done: names → float training → quantization → a ROM image. Module 12 plugs that image into the computer you built from NAND gates.

## The idea

A model file is just numbers in an agreed order. The order here is the one your `Model.jack` reads (lesson 10.4): tok at 0, pos at 512, g1 at 768, wq 784, wk 1040, wv 1296, wo 1552, g2 1808, w1 1824, b1 2848, w2 2912, b2 3936, gf 3952, every matrix row by row, 3,968 words in all.

`rom_words(q)` lays out the quantized parameters as a list of 3,968 ints. Running `romgen.py` loads `weights.npz`, quantizes it with your `quantize`, and writes `weights.rom`: one word per line as 16 binary digits, the same format as a `.hack` file. In module 12 this file becomes the contents of Hack-AI's `WeightROM`.

The grader checks both `rom_words` and `weights.rom` word by word against your quantized weights, and names the first parameter that's out of place.

## Test it

```
python3 romgen.py
python3 -m grader 11.5
```
