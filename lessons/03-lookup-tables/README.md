# Module 3: Lookup tables and randomness

**Goal:** give the hardware eˣ, 1/x, 1/√x and a random-number source.

Softmax needs eˣ and a division. Normalisation layers need 1/√x. Sampling needs random numbers. None of these can be built from a handful of adders, so hardware cheats in two classic ways: it **looks the answer up** in a ROM, and it gets "randomness" from a **shift register** that runs through a long, fixed sequence.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [3.1 Generating a ROM](3.1-generating-a-rom/) | A script that writes ROM chips in HDL | `lutgen.py`, `SquareLUT.hdl` |
| [3.2 Exponential](3.2-exponential/) | eˣ for softmax | `ExpROM.hdl`, `ExpLUT.hdl` |
| [3.3 Division and roots](3.3-division-and-roots/) | 1/x and 1/√x with normalisation | `RecipROM.hdl`, `RecipLUT.hdl`, `RSqrtROM.hdl`, `RSqrtLUT.hdl` |
| [3.4 Pseudo-randomness](3.4-pseudo-randomness/) | A 16-bit LFSR | `LFSR16.hdl` |

**You'll understand:** how chips approximate expensive functions, why softmax subtracts the maximum first, and where a model's "randomness" comes from.

## The one allowed generator

The ROM chips (`SquareLUT`, `ExpROM`, `RecipROM`, `RSqrtROM`) have up to 256 constant entries. You don't wire those by hand: your `lutgen.py` writes their HDL, the way a real ROM is burned by a programmer. Everything around the ROMs (`ExpLUT`, `RecipLUT`, `RSqrtLUT`) you write yourself.

All the table formulas round with Python's `round()`.
