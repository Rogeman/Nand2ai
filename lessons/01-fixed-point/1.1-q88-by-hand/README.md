# Lesson 1.1: Q8.8 by hand

**Turn in:** `q88.csv`, with every empty cell filled in.

## Background

**Why fractions at all?** A neural network is, underneath, a long list of numbers called *weights*, and almost all of them are small fractions: 0.37, -1.25, 0.004. Every computation the network does is "multiply some inputs by some weights and add them up". So before we can build any AI hardware, we have to decide how a fraction is stored in a row of wires.

There are two big families of answers:

- **Floating point** (`float32`, `float16`, `bfloat16`) stores a number like scientific notation: a sign, a few significant digits (the *mantissa*) and an exponent that says where the binary point goes. The point "floats", so one format covers both 0.000001 and 1,000,000. The price is hardware: every addition has to line up two exponents, add, then renormalise.
- **Fixed point** puts the binary point in the same place for every number, forever. The hardware is just integer hardware. You give up range in exchange for simplicity.

```
 Q8.8 word:   s i i i i i i i . f f f f f f f f
              └──── integer ──┘   └── fraction ──┘
 bit weights: -128 64 32 ... 1  .  1/2 1/4 ... 1/256
```

The name **Qm.n** means m integer bits (including the sign) and n fraction bits. Q8.8 splits our 16-bit word half and half. It is not the only choice: Q4.12 has finer resolution but a range of only ±8; Q12.4 is the opposite. Choosing a format is a trade between *range* (how big a number you can hold before it overflows) and *resolution* (the smallest step you can tell apart).

**This is how real AI chips work too.** Training is usually done in floating point, but running a trained model (*inference*) is very often done with small integers. Google's first TPU did its arithmetic on 8-bit integers. Phones run models in int8 or even 4-bit formats, because integer multipliers are much smaller and cheaper in energy than floating-point ones. The idea is always the same as Q8.8: a stored integer plus an agreed *scale factor* that turns it back into a real value. Modern toolkits call this **quantization**, and you will do it for real in Module 11.

**Quantization error.** Rounding 0.3 to 77/256 introduces an error of at most half a step (1/512). For one number that is nothing. A network does millions of multiply-adds, though, so these tiny errors add up, and one of the themes of the whole course is designing so that they stay harmless. Neural networks turn out to be remarkably tolerant of this kind of noise, which is exactly why low-precision hardware works.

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
