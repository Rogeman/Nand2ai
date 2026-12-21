# Lesson 7.2: Fixed-point numbers in Jack

**Turn in:** `Fixed.fromInt`, `Fixed.toInt`, `Fixed.fromRatio` and `Fixed.print` in [`lessons/jack/Fixed.jack`](../../jack/Fixed.jack).

## Background

**Numbers without a number type.** Jack has only 16-bit integers. Instead of adding a new type to the language, we *interpret* some integers as Q8.8 fixed-point numbers, and gather the functions that understand that interpretation in one class. This is exactly how fixed-point arithmetic is done in C on microcontrollers and DSPs without floating-point hardware, and how quantized integers are handled in AI libraries: the bits are ordinary integers, and a library knows the scale factor.

**Conversions are where bugs live.** Arithmetic on numbers already in the right format is simple. The hard part is crossing the boundary: turning integers and fractions into Q8.8, and Q8.8 back into something a person can read. Most numerical bugs in real systems happen at these boundaries: mixing up rounding directions, forgetting a scale factor, or overflowing during a conversion.

**Rounding toward zero versus toward minus infinity.** Two "obvious" ways to divide integers disagree for negative numbers:

```
  −7 / 2  →  −3   (truncate toward zero: C, Java, Jack)
  −7 / 2  →  −4   (floor, toward −∞: Python's //, arithmetic shift right)
```

Hardware right-shifts floor; most programming languages truncate. Fixed-point code that mixes the two produces errors of one unit that appear only for negative numbers, which are notoriously hard to spot. Knowing which one each operation uses is part of writing correct numerical code.

**The asymmetric range.** Two's complement has one more negative number than positive ones: −32768 has no positive partner, so negating it gives −32768 back. Every fixed-point library has to decide what to do at this edge. Saturating code treats it carefully; careless code produces a sign flip on the most extreme input.

**Printing is a conversion too.** Writing a fixed-point number in decimal means separating the integer and fractional parts and turning the fraction (out of 256) into hundredths. It's a small version of the same problem every `printf` implementation solves for floating point, where printing a float exactly and efficiently is a famously subtle algorithm.

## The idea

Jack has one number type, a 16-bit int. A Q8.8 number is just an int you read differently, so `Fixed` is a class of functions, not objects. You already have multiplication (an intrinsic) and addition (plain `+`). This lesson adds the conversions you need to get numbers in and out.

| Function | Result | Examples |
| --- | --- | --- |
| `fromInt(i)` | i × 256, saturated to −128.0 … 127.996 | 3 → 768; 200 → 32767; −200 → −32768 |
| `toInt(x)` | ⌊x / 256⌋, rounded **down** | 384 (1.5) → 1; −128 (−0.5) → −1 |
| `fromRatio(n, d)` | n / d in Q8.8, rounded to nearest, halves up | (1, 3) → 85; (−1, 3) → −85; (−1, 2) → −128 |
| `print(x)` | prints x with two decimals, truncated | 384 → `1.50`; −128 → `-0.50`; 1 → `0.00`; −1 → `-0.00`; −32768 → `-128.00` |

For `fromRatio`, −127 ≤ n ≤ 127 and 1 ≤ d ≤ 127, so n × 256 fits in an int. "Halves up" means ⌊n·256/d + ½⌋.

`print` writes with `Output.printChar`, `Output.printInt` and `Output.printString`, and prints nothing else (no newline). The two decimals are ⌊(|x| mod 256) × 100 / 256⌋, with a leading zero when needed.

**Watch out:** Jack's `/` (`Math.divide`) truncates toward zero, but `toInt` rounds toward minus infinity. And −(−32768) is −32768 again in 16 bits.

<details>
<summary>Hint</summary>

x − (x & 255) is a multiple of 256, so dividing it by 256 is exact, whatever the sign.
</details>

## Test it

```
python3 -m grader 7.2
```
