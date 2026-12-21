# Lesson 4.1: Processing element

**Turn in:** `PE.hdl`.

**Allowed parts:** nand2tetris chips, your Module 1 chips and your Module 2 chips.

## Background

**The memory wall.** By the end of Module 2 the multiplier was not the problem any more. Fetching numbers is. Reading a value from off-chip memory costs roughly a hundred times more energy than multiplying it, and memory bandwidth has grown far more slowly than arithmetic speed for decades. Computer architects call this the *memory wall*. A chip that fetches two numbers for every multiplication spends almost all its time and energy moving data, not computing.

**Reuse is the answer.** In a matrix product C = A × B with n × n matrices, each element of A is used n times (once for every column of B) and each element of B is used n times. If you can fetch each number once and *reuse* it n times, you cut memory traffic by a factor of n. The question is how to deliver the same number to n different multipliers without a big, slow broadcast network.

**Systolic arrays.** In 1978 H. T. Kung and Charles Leiserson proposed an elegant answer: arrange simple processing elements in a grid, and let each one pass its inputs to its neighbour after using them. Data flows through the grid in rhythmic pulses, like blood pumped by a heart (*systole* is the heart's contraction). Every wire is short and goes only to a neighbour, which makes the design fast, regular and easy to lay out on silicon.

```
           b                   b                   b
           ▼                   ▼                   ▼
   a ──► [PE] ──► a ──►      [PE] ──► a ──►      [PE] ──►
           │                   │                   │
           ▼ b                 ▼ b                 ▼ b
     each PE: multiply, accumulate, pass a right and b down
```

The idea sat mostly in textbooks until 2016, when Google revealed that its Tensor Processing Unit (TPU) was built around a 256 × 256 systolic array: 65,536 MACs, each one a processing element like the one you build here. Systolic designs are now inside TPUs, many phone NPUs and dedicated AI chips, and GPU "tensor cores" use closely related ideas.

**Output stationary.** There are several ways to choreograph a systolic array, named after which values stay put. In ours, each PE keeps its own *output* (one element of C) in its accumulator while A and B flow past: an **output-stationary** design. The original TPU was **weight-stationary**: weights stay loaded in the PEs and partial sums flow down. The trade-off is which data you most want to avoid moving.

**One PE.** This lesson's chip is the unit cell: your MAC, plus two registers that hand the operands on one clock later. Those two registers are what turn a pile of MACs into a pipeline.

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
