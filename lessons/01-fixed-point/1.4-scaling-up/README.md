# Lesson 1.4: Scaling up

**Turn in:** `Mul16.hdl` (16 x 16 → 32-bit, unsigned, as `outHi`/`outLo`).

**Allowed parts:** nand2tetris chips, `Mul8`, `Add32`, `Inc32`.

## Background

**Divide and conquer in hardware.** Big chips are rarely designed bit by bit. Designers build a small, well-tested block and then tile it. A 16 × 16 multiplier made of four 8 × 8 ones is the classic example, and it is worth seeing as a picture. Write each number as two "digits" in base 256, and multiply as you would two-digit numbers in school:

```
                 aH      aL
           ×     bH      bL
           ─────────────────
                      aL·bL        shift 0
              aH·bL                shift 8
              aL·bH                shift 8
        aH·bH                      shift 16
        ─────────────────────────
        │   Hi (bits 16-31)  │  Lo (bits 0-15)  │
```

Each block is a full 16-bit product, and the shifts only decide where its wires land. In hardware a shift by a constant costs nothing: it is just a choice of which wire goes where.

**Same cost, different shape.** Four 8 × 8 multipliers have about 4 × 64 = 256 one-bit cells, the same as one 16 × 16 multiplier (16² = 256). The square law from lesson 1.3 has not gone away. What you gained is *reuse*: one verified block, used four times.

**Where this shows up in real AI hardware.** The same decomposition appears all over modern accelerators:

- Chips that support several precisions often build a wide multiplier out of narrow ones. The same silicon can then do one 16-bit product or four 8-bit products per cycle, which is why int8 throughput on a GPU is quoted at several times its fp16 throughput.
- Software libraries that need more precision than the hardware has (big-number arithmetic, cryptography) split numbers into limbs exactly like this.
- The *Karatsuba* trick does the same job with three products instead of four, by reusing (aH + aL)(bH + bL). It is not worth it at this size, but at thousands of bits it is what makes big-number multiplication fast.

**Bit alignment.** The trickiest part of this lesson is not arithmetic, it is bookkeeping: making sure each product's bits land at the right position across two 16-bit buses. That bookkeeping (which bit means what) is a large part of real hardware design, and it will come back every time we change number formats.

## The idea

You could build a 16-row version of `Mul8`, but there is a more interesting way, one that hardware designers use constantly: **divide and conquer**.

Split each input into a high byte and a low byte, `a = aH·256 + aL` and `b = bH·256 + bL`. Then

```
a·b = aL·bL  +  (aH·bL + aL·bH)·256  +  aH·bH·65536
```

That is four 8 x 8 products (four `Mul8`s), shifted by 0, 8, 8 and 16 bits, then added with 32-bit adders.

Shifting by 16 is free: the product goes straight into the `Hi` bus. Shifting by 8 straddles the two buses. The low byte of the product lands in bits 8 to 15 of `Lo`, and its high byte lands in bits 0 to 7 of `Hi`.

<details>
<summary>Hint</summary>

Split a part's output where it is created: `Mul8(a=a[8..15], b=b[0..7], out[0..7]=pLo, out[8..15]=pHi)`. Then place the pieces: `Add32(..., bLo[8..15]=pLo, bLo[0..7]=false, bHi[0..7]=pHi, bHi[8..15]=false, ...)`.
</details>

If your `Mul8` or `Add32` isn't finished, the grader uses the course's reference version so you can still work on this lesson. If yours has a bug, the grader tells you so.

## Test it

```
python3 -m grader 1.4
```

To use the nand2tetris Hardware Simulator, copy your `Mul8.hdl`, `Add32.hdl` and `Inc32.hdl` into this folder first.
