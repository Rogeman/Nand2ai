# Lesson 3.2: Exponential

**Turn in:** `ExpROM.hdl` (generated) and `ExpLUT.hdl`.

**Allowed parts:** nand2tetris chips for `ExpROM`; nand2tetris chips and `ExpROM` for `ExpLUT`.

## The idea

Softmax turns scores into probabilities: pᵢ = e^(xᵢ) / Σⱼ e^(xⱼ). eˣ grows fast: e¹⁰ is 22,026, far past Q8.8's 127.996. The standard trick is to subtract the maximum first. The result is mathematically the same (the factor e^(−max) cancels), and now every exponent is ≤ 0, so every eˣ is between 0 and 1. That means one table covering x in \[−8, 0) is enough: below −8, eˣ < 0.00034, which is 0 in Q8.8 anyway.

**The table.** 256 entries over 8 units is one entry per 1/32:

```
ExpROM[i] = round(256 · e^((i − 256) / 32))      i = 0 … 255
```

Entry 0 is x = −8 (value 0), entry 255 is x = −1/32 (value 248).

**The lookup.** For a Q8.8 word x with −2048 ≤ x < 0 (that is −8 ≤ x < 0), the index is x / 8 rounded down, plus 256. In bits that is simply **bits 3 to 10 of x**. Check: −2048 = 0xF800 has bits 3..10 = 0; −1 = 0xFFFF has bits 3..10 = 255.

**`ExpLUT`:**

| x | out |
| --- | --- |
| x ≥ 0 | 1.0 (256) |
| −8 ≤ x < 0 | `ExpROM[bits 3..10 of x]` |
| x < −8 | 0 |

Softmax only ever asks for x ≤ 0, and x = 0 (the maximum itself) must give exactly 1.0, which is why x ≥ 0 returns 1.0 rather than a real eˣ.

<details>
<summary>Hint</summary>

x ≥ −8 for a negative x means bits 11 to 15 are all 1.
</details>

## Test it

Add an `exp_table()` to `lutgen.py` (the stub shows where), run `python3 lutgen.py`, then

```
python3 -m grader 3.2
```
