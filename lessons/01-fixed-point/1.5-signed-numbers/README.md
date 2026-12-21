# Lesson 1.5: Signed numbers

**Turn in:** `SMul16.hdl` (signed 16 x 16 → 32-bit, as `outHi`/`outLo`).

**Allowed parts:** nand2tetris chips, `Mul8`, `Mul16`, `Add32`, `Inc32`.

## Background

**Why two's complement won.** Nand2tetris already uses two's complement for negative numbers: the top bit has weight −2¹⁵ instead of +2¹⁵. Its great advantage is that addition and subtraction do not care about signs. The same adder adds signed or unsigned numbers, and the result's bits are identical. Every modern processor uses it for that reason.

```
  bit:      15     14   13  ...  1   0
  weight: -32768  16384 8192 ... 2   1

  1111 1111 1111 1111 = -32768 + 32767 = -1
  1000 0000 0000 0000 = -32768
```

**Multiplication does care.** The low half of a product comes out the same whether you read the inputs as signed or unsigned, but the high half does not. Try it with 4 bits: `1111` is 15 unsigned and -1 signed. 15 × 15 = 225 = `1110 0001`, while -1 × -1 = 1 = `0000 0001`. Same low half, different high half. That is why real instruction sets have separate instructions for signed and unsigned "multiply high" (`IMUL` vs `MUL` on x86, `MULH` vs `MULHU` on RISC-V), and only one "multiply low".

**Correct instead of rebuild.** You could build a new signed multiplier from scratch. Real hardware rarely does. Instead it takes the unsigned product and applies a cheap correction based on the sign bits, which is what the formula in this lesson derives. It is a recurring pattern: a little algebra on paper saves a lot of gates.

**Why signs matter for AI.** Weights in a trained network are positive and negative in roughly equal numbers. A negative weight means "this input is evidence *against*": a pixel that makes a digit less likely to be a 7, a character that makes a name less likely to end here. Without signed multiplication, a network could only ever add evidence, never subtract it. Signed integer multiply is the operation that int8 AI accelerators perform billions of times per second.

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
