# Lesson 2.2: A wide register

**Turn in:** `Register32.hdl`.

**Allowed parts:** nand2tetris chips, including the clocked ones (`DFF`, `Bit`, `Register`).

## The idea

A Q8.8 product is a 32-bit Q16.16 number, and a sum of products must stay 32 bits until the very end (lesson 2.4 shows why). So the accumulator needs a 32-bit register. Pins are at most 16 bits wide, so the value travels on two buses, `Hi` and `Lo`, as in Module 1.

```
if load(t) then out(t+1) = in(t)
           else out(t+1) = out(t)
```

This is a short lesson: two `Register`s sharing one `load`. Its real job is to get you comfortable with clocked tests before the MAC. Read the [module README](../README.md) on how a clocked test steps through time, then look at `Register32.cmp`: the `time` column counts clock cycles, and each row shows the outputs right after that cycle's clock edge.

## Test it

```
python3 -m grader 2.2
```
