# Lesson 3.4: Pseudo-randomness

**Turn in:** `LFSR16.hdl`.

**Allowed parts:** nand2tetris chips.

## The idea

A language model doesn't always pick the most likely next character: it **samples**, which needs random numbers. Hardware has no dice, so it uses a linear-feedback shift register (LFSR): a register that shifts right by one bit every step, with a new top bit made by XORing a few of its own bits. With the right "taps" it visits every non-zero 16-bit value exactly once before repeating, a period of 2¹⁶ − 1 = 65,535.

The taps here are bits 0, 2, 3 and 5 (the polynomial x¹⁶ + x¹⁴ + x¹³ + x¹¹ + 1):

```
bit   = b0 ^ b2 ^ b3 ^ b5
state = (state >> 1) | (bit << 15)
```

From the seed 0xACE1 the sequence starts 0xACE1, 0x5670, 0xAB38, 0x559C, …

**The chip.**

```
on each clock:  if load       state ← seed
                else if next  state ← step(state)
                else          state ← state
out = state
```

`load` wins over `next`. A seed of 0 is a fixed point (0 shifts to 0 forever), so software must never seed with 0.

The same seed always gives the same sequence. That is a feature: with a fixed seed, your Hack-AI computer will generate exactly the same "random" text as the course reference, which is how the capstone is graded.

The grader checks 100 outputs for two hidden seeds, and that the period from 0xACE1 is 65,535.

## Test it

```
python3 -m grader 3.4
```
