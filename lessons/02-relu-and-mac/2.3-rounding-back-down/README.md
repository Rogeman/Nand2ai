# Lesson 2.3: Rounding back down

**Turn in:** `Round32to16.hdl`.

**Allowed parts:** nand2tetris chips and your Module 1 chips.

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
