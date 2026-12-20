# Lesson 5.2: The extended ALU

**Turn in:** `ALUAI.hdl`.

**Allowed parts:** nand2tetris chips and your Module 1 to 3 chips.

## The idea

The new operations live next to the Hack ALU and share its inputs and outputs. When `ai` = 0, `ALUAI` must be indistinguishable from the Hack ALU (the grader reruns the original ALU tests). When `ai` = 1, `op` picks an AI operation:

| op | out |
| --- | --- |
| 0 | `FMul(x, y)` |
| 1 | `ReLU16(u)` |
| 2 | `ExpLUT(u)` |
| 3 | `RecipLUT(u)` |
| 4 | `RSqrtLUT(u)` |
| 5 | `rnd` |
| 6, 7 | 0 |

where u = x if `srcD` = 1, else y. In the CPU, x is D and y is A or M, as in Hack.

`zr` and `ng` describe `out` in both modes (out = 0, out < 0), so jumps work on AI results too.

`rnd` is an input, not a chip inside the ALU: the random-number generator has state, and an ALU must stay combinational. The CPU (lesson 5.3) owns the `LFSR16` and feeds its output in here.

This is where the cost of the new instructions shows: the original ALU is a few dozen gates; `FMul` alone is several hundred, and the lookup tables add hundreds more.

## Test it

```
python3 -m grader 5.2
```
