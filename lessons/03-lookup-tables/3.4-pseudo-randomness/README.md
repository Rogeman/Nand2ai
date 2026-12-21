# Lesson 3.4: Pseudo-randomness

**Turn in:** `LFSR16.hdl`.

**Allowed parts:** nand2tetris chips.

## Background

**Why a model needs randomness.** A language model doesn't output a character; it outputs a probability for every possible character. If you always pick the most likely one (*greedy decoding*), the model becomes repetitive and boring: it writes the same name every time. *Sampling* picks a character at random, weighted by those probabilities, so that likely characters are chosen often and unlikely ones occasionally. Random numbers are also used during training: to initialise weights, to shuffle data and for techniques like dropout.

**Computers can't roll dice.** Digital logic is deterministic. So almost every program uses a **pseudo-random number generator** (PRNG): a deterministic process whose output *looks* random. A good PRNG passes statistical tests, has a very long period before it repeats, and is cheap. Real hardware *true* random sources exist (they measure electrical noise), but they're slow, and they are used for cryptography, not for sampling text.

**The LFSR.** A linear-feedback shift register is the cheapest PRNG there is: a shift register and a few XOR gates.

```
        ┌──────────────── XOR of taps ◄──────────────────┐
        ▼                                                │
     [b15][b14][b13] ... [b5][b4][b3][b2][b1][b0]        │
                          │       │   │       │          │
                          └───────┴───┴───────┴──────────┘
        shift right each clock ──►
```

With well-chosen taps (a *primitive polynomial*, in the language of finite-field maths) it cycles through every non-zero state before repeating. LFSRs are everywhere: Wi-Fi and Bluetooth use them to scramble data, CRC checksums are built on them, GPS satellites use them to generate their signals, and chips use them to generate test patterns for themselves.

**Not good randomness.** Consecutive LFSR outputs are strongly related (each is mostly the previous one shifted), so an LFSR would be a poor choice for statistics or cryptography. Software libraries use better generators such as PCG or the Mersenne Twister. For picking the next character of a made-up name, an LFSR is plenty.

**Reproducibility is a feature.** The same seed gives the same sequence. Machine-learning practitioners fix their random seeds for exactly this reason: a run can be repeated bit for bit, which makes bugs reproducible and results checkable. The capstone relies on it to grade your machine's "random" output.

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
