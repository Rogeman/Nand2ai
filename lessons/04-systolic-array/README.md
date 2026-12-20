# Module 4: The systolic matrix unit

**Goal:** multiply 4 × 4 matrices in hardware the way a TPU does.

A transformer is mostly matrix products. You could compute them with one MAC, one product at a time, but then the multiplier spends most of its time waiting for operands to arrive from memory. A **systolic array** fixes that: a grid of MACs where each operand, once fetched, is passed from neighbour to neighbour and used by every cell in its row or column. Data pulses through the grid like blood through a heart (hence "systolic"), and an n × n grid does n² multiplications per clock.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [4.1 Processing element](4.1-processing-element/) | A MAC that passes its inputs on | `PE.hdl` |
| [4.2 A 2 × 2 grid](4.2-a-2x2-grid/) | Four PEs wired together | `Systolic2x2.hdl` |
| [4.3 Skewing the inputs](4.3-skewing-the-inputs/) | Delay lines | `Skew4.hdl` |
| [4.4 The full array](4.4-the-full-array/) | 16 PEs plus skewing | `SystolicArray4x4.hdl` |
| [4.5 The MXU](4.5-the-mxu/) | Buffers, sequencing and a memory interface | `MXU.hdl` |

**You'll understand:** why moving data matters as much as arithmetic, and why everything in AI is turned into matrix products.

## Speed

A 4 × 4 array of PEs is a lot of chips. To keep the grader fast, from this module on it simulates your Module 1 chips, `Register32` and `Round32to16` with the course's reference versions (they were already tested in their own lessons). Your `MAC` and everything you build here are simulated from your HDL.
