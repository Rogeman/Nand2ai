# Lesson 1.6: Fixed-point multiply

**Turn in:** `Sat32to16.hdl` and `FMul.hdl`.

**Allowed parts:** nand2tetris chips for `Sat32to16`; nand2tetris chips and your Module 1 chips for `FMul`.

## Background

**Products change format.** Fixed point has a rule that floating point hides from you: when you multiply, the scale factors multiply too. A Qa.b number times a Qc.d number is a Q(a+c).(b+d) number. Q8.8 × Q8.8 is Q16.16, a 32-bit number with the binary point in the middle. To store it back in 16 bits, you keep a 16-bit *window* of it, and throw away bits on both sides:

```
 Q16.16 product (32 bits):
 31          24 23          16 15           8 7            0
 [ overflow?  ][  integer part (8) ][ fraction (8) ][  lost   ]
               └──────────── kept: Q8.8 ───────────┘
```

- The bits **below** the window are fraction too small for Q8.8. Dropping them is a rounding decision.
- The bits **above** the window are integer part too large for Q8.8. If they carry information, the result doesn't fit and we have overflow.

**Saturate, don't wrap.** Integer hardware normally wraps around on overflow: 127 + 1 becomes -128. For counting loop iterations that's fine. For signals it's a catastrophe, because a value that should be "very large" becomes "very negative", the opposite of the truth. Signal-processing chips (DSPs) solved this decades ago with **saturating arithmetic**: on overflow, clamp to the largest or smallest representable value. Many processors have dedicated instructions for it, such as ARM's `QADD` and the saturating SIMD instructions on x86, and AI accelerators saturate when they convert wide accumulators back to narrow formats. A saturated value is still wrong, but it is wrong in the right direction, and a neural network usually shrugs it off.

**The whole pipeline.** Here is what one Q8.8 multiplication looks like now that every piece exists:

```
 x (Q8.8) ─┐
           ├─► SMul16 ─► 32-bit Q16.16 ─► Sat32to16 ─► x·y (Q8.8)
 y (Q8.8) ─┘
```

Every later neuron, attention score and transformer block uses this chip, either directly or through the MAC and the systolic array built from it. Real accelerators make exactly the same moves (multiply narrow, compute wide, saturate back to narrow); they just do it thousands of times in parallel.

**Rounding down is a choice.** Dropping the low bits rounds toward minus infinity, which makes results slightly too small on average. Over thousands of operations that bias adds up. Module 2 fixes it with round-to-nearest, the same choice real quantized hardware makes.

## The idea

Multiply two Q8.8 numbers as integers and the scale factors multiply too: (x·256) × (y·256) = (x·y)·65536. The 32-bit product is a **Q16.16** number, with 16 fraction bits. To get back to Q8.8, keep bits 8 to 23.

Worked example, 1.5 × 1.5:

```
1.5 → 384    384 × 384 = 147456 = 0x0002_4000
bits 8..23 = 0x0240 = 576 → 576 / 256 = 2.25 ✓
```

Keeping bits 8 to 23 throws away the low 8 bits, which rounds **down** (toward minus infinity, because it is an arithmetic shift). Module 2 adds round-to-nearest. Here, rounding down is the spec.

**Saturation.** The result fits in Q8.8 only if bits 23 to 31 of the product are all the same: all 0 for a positive result, all 1 for a negative one. Otherwise the true value is outside -128 to +127.996. Wrapping around would turn a large positive number into a negative one, which is a disaster in a neural network. So `Sat32to16` clamps instead: 0x7FFF if the product is positive, 0x8000 if it is negative.

<details>
<summary>Hint</summary>

"All 0" is the negation of "any bit is 1", and `Or8Way` answers "any bit is 1". For "all 1", invert the bits first. The constants 0x7FFF and 0x8000 can be wired straight into a `Mux16`: `a[0..14]=true, a[15]=false`.
</details>

`FMul` is then two parts: `SMul16` feeding `Sat32to16`. This is the chip that every neuron, attention head and transformer block in the rest of the course is built on.

## Test it

```
python3 -m grader 1.6
```
