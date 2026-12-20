# Lesson 1.2: Wider adders

**Turn in:** `Add32.hdl` and `Inc32.hdl`.

**Allowed parts:** nand2tetris chips (`Add32` may also be used inside `Inc32`).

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
