# Lesson 7.2: Fixed-point numbers in Jack

**Turn in:** `Fixed.fromInt`, `Fixed.toInt`, `Fixed.fromRatio` and `Fixed.print` in [`lessons/jack/Fixed.jack`](../../jack/Fixed.jack).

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
