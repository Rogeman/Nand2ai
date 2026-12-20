# Lesson 4.1: Processing element

**Turn in:** `PE.hdl`.

**Allowed parts:** nand2tetris chips, your Module 1 chips and your Module 2 chips.

## The idea

A processing element (PE) is a MAC with two extra registers. Every clock it multiplies the operand arriving from the left (`aIn`) by the one arriving from above (`bIn`), adds the product to its accumulator, and passes both operands on, one clock later, to its right and lower neighbours.

```
on each clock:  aOut ← aIn
                bOut ← bIn
                acc  ← (clear ? 0 : acc) + aIn × bIn
out = Round32to16(acc)
```

`aOut` and `bOut` are registered: they show what came in on the **previous** clock. That one-clock delay is what lets data march across the grid in step.

```
          bIn
           │
   aIn ──▶ PE ──▶ aOut
           │
          bOut
```

There is no `en`: a PE always accumulates. When no data is flowing, its inputs are 0 and it adds 0.

## Test it

```
python3 -m grader 4.1
```
