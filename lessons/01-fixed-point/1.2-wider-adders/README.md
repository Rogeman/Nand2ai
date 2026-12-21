# Lesson 1.2: Wider adders

**Turn in:** `Add32.hdl` and `Inc32.hdl`.

**Allowed parts:** nand2tetris chips (`Add32` may also be used inside `Inc32`).

## Background

**Why 32 bits?** When you multiply two n-bit numbers the result can need 2n bits: 255 × 255 needs 16 bits, and 65535 × 65535 needs 32. Every multiplier in this course therefore produces a double-width result, and we need adders that can work at that width. Later, in Module 2, the same 32-bit adder becomes the heart of the *accumulator* that sums up a neuron's products.

**How an adder chains.** Recall the ripple-carry adder from nand2tetris: a column of full adders, each passing its carry to the next one up.

```
   a31 b31        a16 b16    a15 b15        a0 b0
    │   │          │   │      │   │          │  │
   [FA]◄─ ... ◄──[FA]◄──c16──[FA]◄─ ... ◄──[FA]◄─ 0
    │              │          │              │
   s31            s16        s15            s0
   └──── high 16 bits ───┘    └──── low 16 bits ───┘
```

A 32-bit adder is just this column made twice as tall. The only interesting wire is the one between bit 15 and bit 16. It is the one `Add16` hides from you, and recovering it is the whole exercise. This is also how real processors handle numbers wider than their adders: the x86 `ADC` (add with carry) instruction exists precisely to chain a low-half addition into a high-half one.

**Carries are why adders are slow.** In a ripple-carry adder the top sum bit cannot settle until the carry has rippled through every position below it. Doubling the width doubles the worst-case delay. Real chips use cleverer *carry-lookahead* or *carry-select* adders that compute carries in parallel, spending more gates to save time. We keep the simple version, because in the simulator gates are free and time is not measured, but keep the idea in mind: in hardware, there is always a trade between **area** (how many gates) and **delay** (how long until the answer is ready).

**Modular arithmetic.** A 32-bit adder computes the sum modulo 2³², throwing away any carry out of bit 31. That is the same for signed and unsigned numbers, which is one of the reasons two's complement won: one adder serves both.

## The idea

Multiplying two 16-bit numbers gives a 32-bit result, so before we can multiply we need to add 32-bit numbers. A 32-bit value travels on two 16-bit buses (see the [module README](../README.md)).

Adding the low halves with `Add16` is easy. The catch: `Add16` throws away its carry out of bit 15, and the high half needs it. You have to recover that carry from what you can see: the top bits of the two inputs and the top bit of the sum.

Think about bit 15 in isolation. When do two bits plus an incoming carry produce a carry out? Write the truth table for `a15`, `b15` and `s15` (the sum bit) and look for a pattern.

<details>
<summary>Hint 1</summary>

If `a15` and `b15` are both 1, there is always a carry. If both are 0, never. If exactly one is 1, there was a carry out exactly when the sum bit came out 0 (because 1 + carry-in = 10 in binary).
</details>

<details>
<summary>Hint 2</summary>

In HDL, a constant bus is written with `true`/`false`, and a single bit can be wired into a wider pin: `Add16(a=x, b[0]=carry, b[1..15]=false, out=y)` adds `carry` to `x`. One part output can feed several places: `Add16(..., out=outLo, out[15]=topBit)`.
</details>

`Inc32` is one line once `Add32` works.

## Test it

```
python3 -m grader 1.2
```

You can also run `Add32.tst` in the nand2tetris Hardware Simulator. It uses its own builtin versions of the nand2tetris chips.
