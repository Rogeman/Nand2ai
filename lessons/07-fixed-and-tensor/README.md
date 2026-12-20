# Module 7: The Jack Fixed and Tensor libraries

**Goal:** a small NumPy for Hack-AI, with matrix products on the MXU.

Assembly is no way to write a transformer. This module moves up to Jack: your compiler learns the AI instructions, and you write two classes that the rest of the course is built on. `Fixed` handles Q8.8 numbers; `Tensor` handles 2-D arrays of them, with a matrix product that runs on your MXU.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [7.1 Compiler intrinsics](7.1-compiler-intrinsics/) | `Fixed.mul` and friends as single VM commands | your Jack compiler |
| [7.2 Fixed-point numbers in Jack](7.2-fixed-point-numbers-in-jack/) | Conversions and printing | `Fixed.jack` |
| [7.3 Tensors](7.3-tensors/) | Shape, storage, elementwise operations | `Tensor.jack` |
| [7.4 Matrix product in software](7.4-matrix-product-in-software/) | 32-bit accumulation in 16-bit Jack | `Tensor.matmul` |
| [7.5 Matrix product on the MXU](7.5-matrix-product-on-the-mxu/) | Tiling, padding, accumulate mode | `Tensor.matmul` |
| [7.6 Row operations](7.6-row-operations/) | Softmax and argmax | `Tensor.softmax`, `Tensor.argmax` |

**You'll understand:** what a tensor library like NumPy or PyTorch does underneath: memory layout, tiling, and dispatching work to an accelerator.

Your classes go in [`lessons/jack/`](../jack/); read its README first.
