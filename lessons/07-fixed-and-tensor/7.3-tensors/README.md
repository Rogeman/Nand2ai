# Lesson 7.3: Tensors

**Turn in:** `Tensor.new`, `dispose`, `rows`, `cols`, `get`, `set`, `add`, `scale` and `transpose` in [`lessons/jack/Tensor.jack`](../../jack/Tensor.jack).

## Background

**What a tensor is.** In machine learning a *tensor* is simply an n-dimensional array of numbers: a scalar has 0 dimensions, a vector 1, a matrix 2, a batch of images 4 (batch, height, width, colour). Everything a neural network handles (inputs, weights, activations, gradients) is a tensor, and libraries like NumPy, PyTorch and JAX are, at heart, tensor libraries. Our models only need 2-D tensors, which keeps things simple without losing anything essential.

**Shape plus a flat block of memory.** Memory is one long line of words, so a 2-D tensor has to be *laid out* in it. The standard choice is **row-major** order: row 0, then row 1, and so on.

```
 logical 2 × 3 tensor          flat storage (row-major)
 ┌──────────────┐
 │ a   b   c    │    data: [ a  b  c  d  e  f ]
 │ d   e   f    │    index:  0  1  2  3  4  5
 └──────────────┘
 element (i, j) is data[i * cols + j]
```

C, NumPy (by default) and PyTorch use row-major; Fortran and MATLAB use column-major. The choice matters for speed: walking along a row reads consecutive memory, which caches and memory systems love; walking down a column jumps around. NumPy and PyTorch also store *strides*, the step in memory for each dimension, which lets operations like transpose create a new view without copying any data. We keep it simpler and copy.

**Broadcasting.** The rule that adds a one-row tensor to every row of a bigger one is a special case of NumPy's *broadcasting*: when shapes differ, the smaller one is conceptually repeated to match. It's how a layer adds the same bias vector to every input in a batch, and it saves both memory and code.

**Who frees the memory?** Python and PyTorch free tensors automatically when nothing refers to them any more (reference counting and garbage collection). Jack has no garbage collector, so every tensor you create must be disposed of explicitly, as in C. On a machine with a few thousand words of heap, a leak in a loop that runs once per character would bring the whole model down. Deep-learning frameworks on GPUs have the same concern at larger scale: running out of GPU memory is one of the most common errors in practice, and frameworks include caching allocators to manage it.

**Functional style.** Operations that return new tensors and leave their inputs alone are easier to reason about and to test, which is why PyTorch's basic operations work this way too (with optional "in-place" versions when memory is tight).

## The idea

A tensor is a block of numbers plus its shape. Every library, from NumPy to PyTorch, stores a 2-D tensor the same basic way: one flat array, row after row, and an index formula.

```
field int rows, cols;
field Array data;        // element (i, j) is data[i * cols + j]
```

Keep exactly these fields: the course's reference functions use the same layout (see the [library README](../../jack/README.md)).

| Method | Result |
| --- | --- |
| `Tensor.new(r, c)` | a new r × c tensor of zeros |
| `dispose()` | frees the data array and the object |
| `rows()`, `cols()` | the shape |
| `get(i, j)`, `set(i, j, v)` | read and write one element |
| `add(b)` | a **new** tensor, this + b, with plain 16-bit `+`. If b has one row and this has several, b is added to every row (that's how a bias is added to a batch) |
| `scale(s)` | a new tensor, every element times s with `Fixed.mul` |
| `transpose()` | a new c × r tensor |

Operations return new tensors and leave their inputs alone. That's convenient, but every new tensor is heap memory: whoever creates one must `dispose` it. The test program checks that after disposing everything, the heap is back to exactly where it started. In Module 10 your whole transformer runs in about 12K words of heap, so leaks matter.

## Test it

```
python3 -m grader 7.3
```
