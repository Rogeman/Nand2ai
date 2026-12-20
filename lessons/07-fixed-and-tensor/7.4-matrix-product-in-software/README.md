# Lesson 7.4: Matrix product in software

**Turn in:** `Tensor.matmul` in [`lessons/jack/Tensor.jack`](../../jack/Tensor.jack), as a plain loop.

## The idea

C = A × B, with C\[i\]\[j\] = Σₖ A\[i\]\[k\] · B\[k\]\[j\]. The loop is easy; the arithmetic isn't. Your result must equal the MXU's **bit for bit**, because lesson 7.5 replaces this loop with the MXU and everything after it must not notice. The MXU adds the exact 32-bit products and rounds once at the end (`Round32to16`: add 0x80, take bits 8 to 23, saturate). Summing `Fixed.mul` products instead rounds every term down and drifts. So this lesson is Module 2's MAC, in software, with only 16-bit ints.

**A 32-bit accumulator in Jack.** Keep it as two ints, hi and lo (for example in two `static` variables of `Tensor`).

1. **Split each factor into bytes.** For a = 256·aₕ + aₗ, take aₗ = a & 255 (0 … 255) and aₕ = (a − aₗ) / 256 (−128 … 127; the division is exact).
2. **Multiply the pieces.** a·b = aₕbₕ·65536 + (aₕbₗ + aₗbₕ)·256 + aₗbₗ. Each piece fits in 16 bits: |aₕbₗ| ≤ 32,640, and aₗbₗ ≤ 65,025 fits as an unsigned 16-bit pattern even though Jack calls it negative.
3. **Add the pieces into (hi, lo).** aₕbₕ goes straight into hi. A piece t·256 is hi += ⌊t / 256⌋ and lo += (t & 255) · 256, with a carry. aₗbₗ goes into lo, with a carry.
4. **Carry.** After lo = lo + x (wrapping), there was a carry out of bit 15 exactly when lo < x **as unsigned numbers**. Jack only compares signed numbers, but adding −32768 to both sides turns an unsigned comparison into a signed one.
5. **Round once** at the end: if hi > 127 the result is 32767, if hi < −128 it is −32768; otherwise add 128 (with carry), check again, and the result is hi · 256 + (lo's bits 8 to 15, read unsigned).

Worked example: 1.5 × 2.5 + 0.25 × 0.25, i.e. 384 × 640 + 64 × 64 = 245,760 + 4,096 = 249,856 = 0x0003_D000. Rounding: (0x0003D000 + 0x80) >> 8 = 0x3D0 = 976 = 3.8125 ✓. With `Fixed.mul` you'd get 960 + 16 = 976 here too, but not in general: for the 4-term dot product of (0.1, 0.1, 0.1, 0.1) with itself (0.1 is stored as 26), the MXU gives 11 and four `Fixed.mul`s give 8.

This is slow (dozens of VM commands per multiply-add), and that's the point of the next lesson.

## Test it

Hidden tests use shapes up to 16 × 64 times 64 × 16, the largest product in the capstone model.

```
python3 -m grader 7.4
```
