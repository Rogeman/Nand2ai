# Lesson 1.1: Q8.8 by hand

**Turn in:** `q88.csv`, with every empty cell filled in.

## The idea

A Q8.8 number is an ordinary 16-bit two's complement word that we agree to read differently: its value is **the integer divided by 256**. The top 8 bits (including the sign) are the integer part and the bottom 8 bits are the fraction.

| Real value | Integer stored | As a 16-bit word |
| --- | --- | --- |
| 1.0 | 256 | `0000 0001 0000 0000` |
| 0.5 | 128 | `0000 0000 1000 0000` |
| -1.0 | -256 | `1111 1111 0000 0000` |
| 0.00390625 (1/256) | 1 | `0000 0000 0000 0001` |

- **Range:** -128.0 (stored as -32768) to +127.99609375 (stored as 32767).
- **Resolution:** 1/256, about 0.0039. Nothing finer can be represented.
- **Encoding a value:** multiply by 256 and round to the nearest integer. For example 0.3 → 76.8 → **77**, which actually means 77/256 = 0.30078125. That small error is called *quantization error*. Every later lesson lives with it.
- **Decoding a word:** divide the integer by 256. That is always exact.

Addition needs no new hardware: adding the stored integers adds the values, because both are scaled by the same 256. Multiplication is different, and that is the rest of this module.

## Your task

Open `q88.csv`. Each line has either a `value` or a `word` (the stored integer, in decimal):

- Lines with a value: fill in the word (round to nearest).
- Lines with a word: fill in the exact value as a decimal number (for example `2.5` or `-0.375`).

Don't change the order of the lines.

## Test it

```
python3 -m grader 1.1
```
