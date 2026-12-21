# Lesson 3.2: Exponential

**Turn in:** `ExpROM.hdl` (generated) and `ExpLUT.hdl`.

**Allowed parts:** nand2tetris chips for `ExpROM`; nand2tetris chips and `ExpROM` for `ExpLUT`.

## Background

**Softmax.** Almost every modern classifier and every language model ends with softmax. It turns a list of arbitrary scores ("logits") into probabilities that are all positive and add up to 1:

```
 scores:        2.0    1.0    0.1
 e^score:       7.39   2.72   1.11     (sum 11.22)
 probabilities: 0.66   0.24   0.10
```

The exponential does two jobs. It makes everything positive, and it exaggerates differences: a score that is 1 higher becomes e ≈ 2.7 times more likely. Attention (Module 9) uses softmax to decide how much each position should listen to every other, and the final layer of our model uses it to turn scores into the odds of each next character.

**The overflow problem and its classic fix.** eˣ explodes: e¹⁰⁰ is far bigger than any 32-bit float can hold, let alone Q8.8. Every real implementation of softmax, from NumPy to the kernels inside GPU libraries, uses the same trick: subtract the maximum score before exponentiating. Since e^(x−m) = eˣ · e^(−m), the common factor cancels in the division and the probabilities are unchanged. Now the largest exponent is exactly 0 and all others are negative, so every eˣ lies in (0, 1]. This lesson is that trick turned into hardware: once inputs are guaranteed ≤ 0, a table over a small range is enough.

**Why only \[−8, 0)?** Because anything below e⁻⁸ ≈ 0.0003 rounds to zero in Q8.8 anyway. A score that is 8 points below the maximum has, in practice, no chance. Knowing what can safely be ignored is how hardware stays small.

**Reading bits as an index.** The neat part of the lookup is that "divide by 8, round down, add 256" needs no arithmetic at all: it is a choice of which bits of x to wire into the ROM's address. Fixed-point formats make this kind of trick possible everywhere. When the scale factors are powers of two, multiplying and dividing by them is just choosing wires.

**Precision.** With one entry per 1/32, the table's step is small compared with how fast eˣ changes in this range, so the error is about the same size as Q8.8's own rounding error. Real hardware often adds *linear interpolation* between two table entries to get more accuracy from a smaller table.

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
