# Lesson 2.1: The cheapest nonlinearity

**Turn in:** `ReLU16.hdl`.

**Allowed parts:** nand2tetris chips.

## Background

**What a neuron is.** An artificial neuron is a very loose cartoon of a brain cell. It takes some inputs x₀, x₁, …, multiplies each by a weight that says how much that input matters, adds them up with a bias, and then decides how strongly to "fire":

```
 x0 ──w0──┐
 x1 ──w1──┤
 x2 ──w2──┼──► Σ + bias ──► f( ) ──► y
 x3 ──w3──┘                 ▲
                      the nonlinearity
```

The function f is called the **activation function**, and this lesson is about why it has to exist.

**Without it, depth is an illusion.** A layer of neurons with no activation is a matrix multiplication, and two matrix multiplications in a row are just one matrix multiplication with a different matrix. A hundred layers would collapse into one, and one linear layer can only draw straight lines (flat planes) through its data. It cannot even learn XOR, which you will see in Module 8. The nonlinearity is what lets each layer bend the space a little, so that many layers can carve out complicated shapes.

**A short history of activations.**

- **Step function** (1950s perceptron): output 1 if the sum is positive, else 0. Simple, but it has no slope, so there is nothing to learn from (Module 8 explains why slope matters).
- **Sigmoid and tanh** (1980s–2000s): smooth S-shaped curves. They work, but they need eˣ, which is expensive in hardware, and their slope vanishes for large inputs, which makes deep networks hard to train.
- **ReLU** (popular since 2010–2012): max(0, x). It made deep networks train much faster, partly because its slope is exactly 1 for every positive input. It is still the default in many networks.
- **GELU, SiLU/Swish** (modern transformers): smooth cousins of ReLU. Large language models mostly use these, but they behave very much like ReLU.

```
 ReLU:        │      ╱
              │    ╱
              │  ╱
  ────────────┼╱────────
              │
```

**Why hardware loves ReLU.** Look at what it costs: a sigmoid needs an exponential and a division; ReLU needs a comparison with zero, and in two's complement the comparison is already done for you by the sign bit. Our transformer in Module 10 uses ReLU in its feed-forward network for exactly this reason.

## The idea

Stack two linear layers and you get one linear layer: (xW₁)W₂ = x(W₁W₂). A network needs a nonlinear function between layers, or depth buys nothing. The cheapest one that works well is the rectified linear unit:

```
ReLU(x) = x   if x ≥ 0
          0   if x < 0
```

In two's complement, "x < 0" is a single wire: bit 15. So ReLU is one multiplexer that chooses between `in` and the constant 0, steered by the sign bit.

| in (Q8.8) | word | out |
| --- | --- | --- |
| 1.5 | 384 | 384 |
| 0 | 0 | 0 |
| −0.00390625 | −1 (0xFFFF) | 0 |
| −128.0 | −32768 (0x8000) | 0 |
| 127.996 | 32767 (0x7FFF) | 32767 |

Compare this with what Module 3 does for eˣ (a 256-entry table) and you'll see why ReLU took over deep learning: it costs one gate per bit.

## Test it

```
python3 -m grader 2.1
```
