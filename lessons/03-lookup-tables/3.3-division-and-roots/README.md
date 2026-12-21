# Lesson 3.3: Division and roots

**Turn in:** `RecipROM.hdl`, `RSqrtROM.hdl` (both generated), `RecipLUT.hdl` and `RSqrtLUT.hdl`.

**Allowed parts:** nand2tetris chips for the ROMs; nand2tetris chips and `RecipROM` for `RecipLUT`; nand2tetris chips and `RSqrtROM` for `RSqrtLUT`.

## Background

**Division is the awkward operation.** Adders take a few gates per bit, multipliers take n² cells, and dividers are worse still: the long-division algorithm decides one quotient bit at a time and can't easily be parallelised. Most hardware avoids dividing whenever it can. The standard trick is to compute the *reciprocal* 1/x once and then multiply by it, because multiplying is something the chip is already good at. Softmax does exactly this: one reciprocal of the sum, then a multiplication for every element.

**Normalise, look up, denormalise.** This is the idea that makes floating point work, and you are about to build it by hand. Any positive number can be written as a *mantissa* in a fixed range times a power of two:

```
 x = 10.0  =  1.25 × 2³
 1/x       =  (1/1.25) × 2⁻³  =  0.8 × 2⁻³  =  0.1
```

So 1/x only needs a table of 1/m for m in \[1, 2), which is a small, gentle curve, plus a shift. Counting leading zeros finds the exponent; the shift by a constant amount is free wiring. 1/√x works the same way, except the exponent has to be even so that its square root is a whole power of two, which is why that lesson normalises in pairs of bits.

```
  x ──► [ find leading 1, shift left by s ] ──► mantissa ──► [ table ] ──► [ shift right ] ──► 1/x
                         │                                                       ▲
                         └──────────────────────── s ────────────────────────────┘
```

**Why 1/√x?** Normalisation layers (Module 10) divide a vector by its root-mean-square length to keep values in a healthy range. 1/√x is famous outside AI too: the "fast inverse square root" trick in the 1999 game *Quake III* used a bit-level hack plus one Newton step to compute it for 3D lighting. GPUs today have a dedicated reciprocal-square-root instruction (`rsqrt`) built on a small table plus refinement, just like your chip.

**Shift stages.** Finding the leading 1 by testing 4, then 2, then 1 bit positions is a *logarithmic shifter* (also called a barrel shifter): each stage either shifts by a fixed power of two or doesn't. Three stages cover shifts from 0 to 7. CPUs use the same structure for their variable shift instructions.

**Good enough is the goal.** The table gives a few units of error in the last place. For normalisation and softmax that is invisible next to the model's own approximations, and it's the same trade real accelerators make.

## The idea

Softmax divides by a sum, and RMSNorm (Module 10) divides by a square root. A direct table over the whole Q8.8 range would need 32,768 entries. Floating-point hardware has a better trick: **normalise** first. Shift the input left until its leading 1 sits in a fixed place, look up the function of that mantissa in a small table, and undo the shift on the output. Shifting by s multiplies by 2ˢ, and

```
1/(x · 2ˢ)  = (1/x) / 2ˢ            → shift the result right by s
1/√(x · 4ˢ) = (1/√x) / 2ˢ           → shift by 2s on the way in, s on the way out
```

Each shift stage is one `Mux16` choosing between the bus and the bus shifted by a fixed amount, which in HDL is just wiring.

## `RecipLUT`: 1/x for 1 ≤ x < 128

Inputs below 1.0 (including all negatives) return 0x7FFF. Softmax only needs x ≥ 1, because the maximum element contributes e⁰ = 1 to the sum.

1. **Normalise.** For a word w in \[256, 32767\] the leading 1 is somewhere in bits 8 to 14. Shift left by 4 if bits 11 to 14 are all 0, then by 2 if bits 13 and 14 are now 0, then by 1 if bit 14 is now 0. Now bit 14 is 1, and the total shift s = 4·z₄ + 2·z₂ + z₁ is between 0 and 6.
2. **Look up** `RecipROM[bits 6..13 of the shifted word]`, where

   ```
   RecipROM[i] = round(32768 / (1 + i/256))       (RecipROM[0] = 32768 = 0x8000)
   ```

3. **Shift back:** out = `RecipROM[i] >> (13 − s)`, a logical shift (fill with 0).

Worked example, x = 2.0 (w = 512, bit 9): shifts of 4 and 1 apply, s = 5, the shifted word is 16384, index 0, entry 32768, and 32768 >> 8 = 128 = 0.5 ✓.

<details>
<summary>Hint</summary>

13 − s = 6 + (7 − s), and 7 − s in binary is just the three shift decisions inverted. So take bits 6 to 15 of the ROM output (a fixed shift by 6), then shift right by 4 if you did *not* shift left by 4, by 2 if you did not shift by 2, and by 1 if you did not shift by 1.

You can't subscript an internal pin, so every stage's `Mux16` should hand out the pieces the next stage needs where it creates them, for example `out[0..13]=low14, out[14]=b14`.
</details>

## `RSqrtLUT`: 1/√x for x > 0

Inputs ≤ 0 return 0x7FFF.

1. **Normalise by pairs of bits.** Shift left by 8 if bits 7 to 14 are all 0, then by 4 if bits 11 to 14 are now 0, then by 2 if bits 13 and 14 are now 0. Now bit 14 or bit 13 is 1, and s = 4·z₈ + 2·z₄ + z₂ is between 0 and 7 (the total shift was 2s).
2. **Look up** `RSqrtROM[bits 7..14 of the shifted word]`, where

   ```
   RSqrtROM[i] = round(32768 / √(i / 128))   for i ≥ 64,   0 for i < 64
   ```

   (indices below 64 never occur after normalising).
3. **Shift back:** out = `RSqrtROM[i] >> (10 − s)`.

Worked example, x = 4.0 (w = 1024, bit 10): the shift by 4 applies, s = 2, the shifted word is 16384, index 128, entry 32768, and 32768 >> 8 = 128 = 0.5 ✓.

The same hint applies, with a fixed shift of 3 and then 4, 2, 1 for the stages you did not take.

## How accurate is it?

| x | RecipLUT | true 1/x | RSqrtLUT | true 1/√x |
| --- | --- | --- | --- | --- |
| 1 | 1.0 | 1.0 | 1.0 | 1.0 |
| 2 | 0.5 | 0.5 | 0.707 | 0.7071 |
| 10 | 0.0977 | 0.1 | 0.3125 | 0.3162 |
| 0.01 | 127.996 (out of range) | 100 | 9.23 | 10.0 |

The errors are a few units in the last place: the price of a 256-entry table, and the same kind of approximation real accelerators make.

## Test it

Add `recip_table()` and `rsqrt_table()` to `lutgen.py`, run it, then

```
python3 -m grader 3.3
```
