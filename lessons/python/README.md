# Your Python

Module 11 trains the model in Python with NumPy, outside Hack-AI, the way real models are trained on bigger machines than the ones they run on. All its files live here, like your Jack library in [`../jack/`](../jack/):

| File | Lesson |
| --- | --- |
| `model.py` | 11.1 the forward pass |
| `grads.py` | 11.2 the backward pass |
| `train.py`, and the `weights.npz` it writes | 11.3 training |
| `quantize.py` | 11.4 quantization |
| `romgen.py`, and the `weights.rom` it writes | 11.5 burning the ROM |

- **Libraries.** Python 3.10 or newer and NumPy (`pip install numpy`). No PyTorch, JAX or other deep-learning frameworks: the point is to write the gradients yourself.
- **Stubs.** A function you haven't written yet raises `NotImplementedError`, and the grader shows its lesson as not started.
- **Imports.** Run your scripts from this folder, so `from model import forward` works. The grader does the same.
- **Data.** The word list is in [`data/`](../../data/) at the top of the repository: train on `names-train.txt`; the grader measures `names-valid.txt`.
