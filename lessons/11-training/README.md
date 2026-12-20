# Module 11: Offline training and quantization

**Goal:** train the model in floating point, then shrink it to Q8.8 without losing what it learned. Python with NumPy, no deep-learning frameworks.

Training on Hack-AI itself would take days, and module 8 showed that Q8.8 is too coarse for gradients. So, as with real language models, the training happens elsewhere: here, in NumPy on your own computer, in float64. Then the weights are rounded to Q8.8 and burned into the weight ROM, and the Jack model from module 10 runs them.

The model learns from 4,647 first names (see [`data/`](../../data/)) and should end up inventing new ones.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [11.1 The model in NumPy](11.1-the-model-in-numpy/) | The forward pass in float | `model.py` |
| [11.2 The backward pass](11.2-the-backward-pass/) | Every gradient, by hand | `grads.py` |
| [11.3 Training](11.3-training/) | A training loop, and trained weights | `train.py`, `weights.npz` |
| [11.4 Quantization](11.4-quantization/) | Float to Q8.8 | `quantize.py` |
| [11.5 Burning the ROM](11.5-burning-the-rom/) | The weight file for Hack-AI | `romgen.py`, `weights.rom` |

**You'll understand:** what training a language model involves, why quantization works at all, and that a model file is a block of numbers in an agreed layout.

Your files go in [`lessons/python/`](../python/).
