# Lesson 2.3: Rounding back down

**Turn in:** `Round32to16.hdl`.

**Allowed parts:** nand2tetris chips and your Module 1 chips.

## Background

**Rounding is a design decision.** Every time a wide number is squeezed into a narrow one, some information is thrown away, and the hardware has to decide which way to round. The common choices:

| Mode | 2.3 → | 2.5 → | 2.7 → | −2.5 → | Cost |
| --- | --- | --- | --- | --- | --- |
| Truncate toward −∞ (floor) | 2 | 2 | 2 | −3 | free: drop the bits |
| Round half up | 2 | 3 | 3 | −2 | one adder |
| Round half to even | 2 | 2 | 3 | −2 | an adder and a little logic |
| Stochastic rounding | 2 or 3, with probability by distance | | | | an adder and a random source |

**Bias versus noise.** A rounding error that is random, sometimes up and sometimes down, mostly cancels out when you add many numbers together. An error that always points the same way does not cancel: it grows with every term. Truncation always rounds down, so its average error is half a step too low. Over a dot product of 16 terms, that's 8 steps of systematic error. Round-to-nearest has an average error close to zero. Real numerics libraries care deeply about this; IEEE floating point uses round-half-to-even by default precisely to avoid even the tiny bias of round-half-up.

**Round once, at the end.** The second idea in this lesson matters even more than the rounding mode: keep sums exact (wide) for as long as possible, and only round when you have to store the result in a narrow format. Every int8 accelerator works this way. Inputs and weights are narrow, products and sums are kept in wide accumulators, and a single *requantization* step at the end scales and rounds the result back down. That one step is the hardware you build here.

**Stochastic rounding** deserves a mention because it is used in real AI training hardware: it rounds up or down at random, with probabilities that make the *expected* result exact. It lets very low-precision training work, because small updates that would always round to zero still survive on average. Module 3 builds the random number generator such a scheme would need.

**Edge cases are the job.** Adding a half can overflow, as the trap in this lesson shows. Real hardware design is full of this: the easy path is a few gates, and most of the work is making sure the extreme inputs still give a sensible answer.

## The idea

`Sat32to16` (lesson 1.6) turns Q16.16 into Q8.8 by keeping bits 8 to 23, which always rounds **down**. One rounding error of up to 1/256 is fine. But a dot product of 16 terms that each rounded down is biased: the errors all point the same way and add up. The fix is to accumulate the exact products in 32 bits and round **once**, at the end, to the nearest value.

Round to nearest = add one half, then round down. In Q16.16, one half of a Q8.8 step is 0x80 (bit 7):

```
out = saturate( (in + 0x00000080) >> 8 )
```

Halfway cases round up (toward +∞): 0x00000180 (1.5 steps) becomes 2, and 0xFFFFFF80 (−0.5 steps) becomes 0.

Worked example: 0.75 × 0.3 in Q8.8.

```
0.75 → 192    0.3 → 77    192 × 77 = 14784 = 0x000039C0
round down:     0x39C0 >> 8 = 0x39 = 57  (0.2227)
round nearest: (0x39C0 + 0x80) >> 8 = 0x3A = 58  (0.2266)   true value 0.2256
```

**The trap.** Adding 0x80 to a number near the top of the 32-bit range (0x7FFFFF80 or above) wraps around to a negative number, and `Sat32to16` would then saturate the wrong way. The true result is positive and far too big for Q8.8, so the answer must be 0x7FFF. Detect the wrap: the input was positive and the sum came out negative.

<details>
<summary>Hint</summary>

`Add32` with the constant `bLo[7]=true` and every other bit false adds 0x80. Take the sum's sign bit out where `Add32` creates it (`outHi[15]=sumSign`), because you can't subscript an internal pin later.
</details>

## Test it

```
python3 -m grader 2.3
```
