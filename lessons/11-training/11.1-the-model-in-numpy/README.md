# Lesson 11.1: The model in NumPy

**Turn in:** `forward` (and `rms`) in [`lessons/python/model.py`](../../python/model.py).

## Background

**Why train somewhere else.** Your Hack-AI model can *run* the network, but training it there would be hopeless: training needs gradients, gradients are often far smaller than Q8.8's 1/256 step, and thousands of steps over thousands of words would take days in the emulator. Real AI works the same way. Models are trained once, at enormous cost, on clusters of GPUs or TPUs in floating point, then shipped to phones, laptops and servers that only run them. Training hardware and inference hardware are often different chips with different number formats.

**The two-implementation pattern.** You're about to write the same model twice: once in Jack with Q8.8 (Module 10) and once in NumPy with float64. That's standard practice. Production teams keep a slow, simple, high-precision *reference* model and check every fast, low-precision implementation against it. When the outputs drift apart, the reference tells you which one is wrong.

```
   float reference (NumPy)          fixed-point target (Jack/Hack-AI)
   ┌───────────────────┐            ┌───────────────────┐
   │ train here        │  weights   │ run here          │
   │ exact softmax     │ ─────────► │ LUT exp, Q8.8     │
   │ mask = -∞         │            │ mask by skipping  │
   └───────────────────┘            └───────────────────┘
```

**Vectorisation.** NumPy hands each operation on a whole array to compiled C code, so one line like `a @ b` replaces three nested Jack loops and runs thousands of times faster than a Python loop. Thinking in whole arrays rather than elements is the main skill of numerical Python, and it's exactly how GPU frameworks think too: a PyTorch model is written the same way, and the framework sends each array operation to the GPU as one kernel.

**Why no framework.** PyTorch or JAX would compute the gradients for you. Writing them by hand in the next lesson is what makes the difference between using deep learning and understanding it. Your NumPy model will be about the size of the forward pass in Karpathy's *nanoGPT*, without the framework underneath.

**Broadcasting.** NumPy lets you combine arrays of different shapes when the shapes line up from the right: an n × 16 array plus a 1 × 16 row adds the row to every row, the same thing your `Tensor.add` did for biases. Most bugs in this kind of code are shape bugs, so print `.shape` often.

**Float tolerances.** The test compares with the reference to within 1e-5, not bit for bit. Floating-point addition isn't associative, so two correct implementations that sum in a different order can disagree in the last digits. That's the reason Module 10 used a bit-exact recipe for Q8.8, and the reason float tests always use a tolerance.

## The idea

Write the module 10 model again, in floating point. It's the same diagram, and NumPy turns each Jack loop into one line:

```
rms(x, g) = x / sqrt(mean(x², per row) + 1/256) × g
x = tok[tokens] + pos[:n]
a = rms(x, g1);  q, k, v = a·wq, a·wk, a·wv
s = q·kᵀ / 4, with s[i][j] = -inf for j > i
h = x + softmax(s, per row) · v · wo
h = h + relu(rms(h, g2)·w1 + b1)·w2 + b2
logits = rms(h, gf) · tokᵀ
```

Two details differ from Q8.8, because float doesn't need the workarounds: the mask really is -∞ (`np.where` with `np.tril`), and softmax is the exact `exp(s - max) / sum`. The 1/256 inside the square root is the same + 1 that your Jack RMSNorm adds.

`forward(params, tokens)` returns an n × 32 array of logits. The test runs it on random weights and hidden token sequences and compares with the course's float reference to within 1e-5.

## Test it

```
python3 -m grader 11.1
```
