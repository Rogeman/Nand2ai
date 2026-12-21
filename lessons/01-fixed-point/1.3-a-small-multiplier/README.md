# Lesson 1.3: A small multiplier

**Turn in:** `Mul8.hdl` (8 x 8 → 16-bit, unsigned).

**Allowed parts:** nand2tetris chips.

## Background

**The most important operation in AI.** If you count what a neural network actually does, almost all of it is multiplying numbers together and adding the results. A single answer from a large language model takes billions of multiplications. Whoever builds the fastest, cheapest multiplier wins, which is why AI chips are, to a first approximation, enormous grids of multipliers with some memory around them. This lesson is your first multiplier.

**Combinational versus sequential.** There are two ways to multiply in hardware:

- **Sequential (shift-and-add over time):** one adder and a register. Each clock cycle, look at one bit of `b`, maybe add `a`, shift, repeat. Small, but it takes n cycles.
- **Combinational (an array multiplier):** lay out all n partial products at once and add them with n-1 adders. The answer appears in one go, but you pay for n adders.

```
   b0 ─► [a or 0] ──┐
   b1 ─► [a<<1 or 0]─(+)──┐
   b2 ─► [a<<2 or 0]──────(+)──┐
    ⋮                          ⋮
   b7 ─► [a<<7 or 0]──────────────(+)──► a·b
```

You are building the second kind. Real AI accelerators also use the fully parallel kind, because they want a new product every clock cycle from every multiplier.

**Why multipliers are big.** An n-bit adder costs about n full adders. An n × n multiplier needs about n² one-bit additions. Going from 8 to 16 bits makes an adder twice as big and a multiplier four times as big. This square law is the single most important fact in AI hardware design. It is why the industry keeps shrinking number formats (from 32 bits to 16, 8 and even 4): halving the width of a multiplier cuts its area, and its energy, by about four. Count the parts in your `Mul8` and you will feel this.

**Real designs.** Production multipliers use tricks you don't need here: *Booth encoding* halves the number of partial products, and *Wallace trees* add them in a balanced tree instead of a chain so the delay grows like log n instead of n. The underlying idea is still the one from school: partial products, then sum.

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
