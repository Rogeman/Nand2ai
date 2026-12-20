# Lesson 1.3: A small multiplier

**Turn in:** `Mul8.hdl` (8 x 8 → 16-bit, unsigned).

**Allowed parts:** nand2tetris chips.

## The idea

Binary long multiplication is simpler than decimal: each digit of `b` is 0 or 1, so each row of the sum is either `a` shifted left, or nothing.

```
        a = 1101   (13)
        b = 1011   (11)
      ---------
           1101    b0 = 1: a << 0
          1101     b1 = 1: a << 1
         0000      b2 = 0: nothing
        1101       b3 = 1: a << 3
      ---------
     10001111      (143)
```

So `a * b` is the sum of 8 *partial products*: partial product *i* is `a` shifted left by *i* places if bit *i* of `b` is 1, and 0 otherwise. Adding them up takes 7 adders. The largest result is 255 × 255 = 65,025, which fits in 16 bits, so nothing overflows.

That is the whole multiplier, and it is *combinational*: no clock and no loop. The result appears as soon as the gates settle. It is also big. Count your parts and compare with the handful you needed for an adder: this is why multipliers dominate the area of AI chips.

<details>
<summary>Hint</summary>

Wiring an 8-bit input into the middle of a 16-bit pin shifts it: `Mux16(a=false, b[3..10]=a, sel=b[3], out=p3)` gives `a << 3` when `b[3]` is 1 and 0 otherwise. Unconnected pin bits are 0.
</details>

## Test it

```
python3 -m grader 1.3
```

The hidden test is exhaustive: all 65,536 pairs of inputs.
