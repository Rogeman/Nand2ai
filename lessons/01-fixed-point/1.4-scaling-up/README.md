# Lesson 1.4: Scaling up

**Turn in:** `Mul16.hdl` (16 x 16 → 32-bit, unsigned, as `outHi`/`outLo`).

**Allowed parts:** nand2tetris chips, `Mul8`, `Add32`, `Inc32`.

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
