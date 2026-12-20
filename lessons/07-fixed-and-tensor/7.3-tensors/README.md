# Lesson 7.3: Tensors

**Turn in:** `Tensor.new`, `dispose`, `rows`, `cols`, `get`, `set`, `add`, `scale` and `transpose` in [`lessons/jack/Tensor.jack`](../../jack/Tensor.jack).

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
