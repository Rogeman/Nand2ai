# Lesson 1.5: Signed numbers

**Turn in:** `SMul16.hdl` (signed 16 x 16 → 32-bit, as `outHi`/`outLo`).

**Allowed parts:** nand2tetris chips, `Mul8`, `Mul16`, `Add32`, `Inc32`.

## The idea

Weights and activations can be negative, so the multiplier must handle two's complement. You don't need a new multiplier: `Mul16` plus a small correction is enough.

A 16-bit word `a` read as unsigned is `a`. Read as signed, it is `a - 65536·a15`, where `a15` is the top bit. Multiply two signed numbers and expand:

```
(a - 65536·a15) · (b - 65536·b15)
  = a·b  -  65536·(a15·b + b15·a)  +  2^32·a15·b15
```

- `a·b` is what `Mul16` already computes.
- The last term is a multiple of 2^32, so it vanishes in a 32-bit result.
- The middle term is a multiple of 65536, so it only touches the **high half**.

So: `outLo` is `Mul16`'s low half unchanged, and `outHi` is `Mul16`'s high half, minus `b` if `a` is negative, minus `a` if `b` is negative. All of that is mod 65536.

<details>
<summary>Hint</summary>

"`b` if `a` is negative, else 0" is a `Mux16` selected by `a[15]`. To subtract `x`, add its two's complement negation: `Not16` then `Inc16`.
</details>

## Test it

```
python3 -m grader 1.5
```
