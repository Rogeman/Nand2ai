# Lesson 1.6: Fixed-point multiply

**Turn in:** `Sat32to16.hdl` and `FMul.hdl`.

**Allowed parts:** nand2tetris chips for `Sat32to16`; nand2tetris chips and your Module 1 chips for `FMul`.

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
