# Lesson 2.4: Multiply-accumulate

**Turn in:** `MAC.hdl`.

**Allowed parts:** nand2tetris chips, your Module 1 chips, `Register32` and `Round32to16`.

## The idea

A dot product x · w = x₀w₀ + x₁w₁ + … is the only thing a neural network really does, billions of times. Hardware does it with a multiply-accumulate unit: one multiplier, one adder and one register, used once per clock.

```
on each clock:  acc ← (clear ? 0 : acc) + (en ? a × b : 0)
outputs:        accHi:accLo = acc        (Q16.16, straight from the register)
                out = Round32to16(acc)   (Q8.8)
```

`a × b` is the exact 32-bit product from `SMul16`, not `FMul`. `clear` and `en` together start a new sum with its first product in the same clock, so dot products can run back to back with no idle cycle.

Worked example, a 4-term dot product (the start of the public test):

| clock | a | b | clear | en | acc after the clock | out |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1.5 | 2.0 | 1 | 1 | 3.0 | 3.0 |
| 2 | −0.5 | 4.0 | 0 | 1 | 1.0 | 1.0 |
| 3 | 0.25 | 0.25 | 0 | 1 | 1.0625 | 1.0625 |
| 4 | 3.0 | −1.0 | 0 | 1 | −1.9375 | −1.9375 |

**Why 32 bits?** Add 100 + 100 − 90 in Q8.8 and the middle step, 200, doesn't fit: it wraps or saturates, and the final answer is wrong. In Q16.16 the partial sum 200 fits easily and the final 110 comes out right. The public test checks exactly this case. Real accelerators do the same: 8-bit inputs, 32-bit accumulators.

<details>
<summary>Hint</summary>

Draw it as a loop: `Register32` → (zero it if `clear`) → `Add32` ← (zero it if not `en`) ← `SMul16`, and the sum goes back into the register with `load=true`. The register's outputs fan out to `accHi`/`accLo`, to the adder, and to `Round32to16`.
</details>

## Test it

```
python3 -m grader 2.4
```
