# Lesson 2.1: The cheapest nonlinearity

**Turn in:** `ReLU16.hdl`.

**Allowed parts:** nand2tetris chips.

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
