# Module 2: ReLU and the MAC unit

**Goal:** build a neuron, a dot product plus a nonlinearity, as one clocked circuit.

Module 1 gave you a multiplier. A neuron needs more: it adds up many products, adds a bias, and passes the result through a nonlinearity. This module adds the three missing pieces (ReLU, a wide register and rounding) and then puts them together: first as a multiply-accumulate unit, the heart of every AI chip, and then as a whole neuron.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [2.1 The cheapest nonlinearity](2.1-the-cheapest-nonlinearity/) | ReLU on a Q8.8 word | `ReLU16.hdl` |
| [2.2 A wide register](2.2-a-wide-register/) | 32-bit storage on two buses | `Register32.hdl` |
| [2.3 Rounding back down](2.3-rounding-back-down/) | Q16.16 to Q8.8 with round-to-nearest | `Round32to16.hdl` |
| [2.4 Multiply-accumulate](2.4-multiply-accumulate/) | `acc ← acc + a × b`, clocked | `MAC.hdl` |
| [2.5 One neuron](2.5-one-neuron/) | A 4-input neuron with bias, ReLU and `done` | `Neuron4.hdl` |

**You'll understand:** that a neuron is one MAC clocked n times plus a ReLU, and why accumulators are wider than the numbers they add.

## Clocked chips in this course

From here on, some chips have state. They work exactly like nand2tetris project 3: the only primitive with memory is `DFF`, and you may use the nand2tetris clocked chips (`Bit`, `Register`, `PC`, the RAMs) as parts.

The tests for a clocked chip are one sequence of steps. Each step sets the inputs, runs one clock cycle (`tick`, `tock`) and then reads the outputs. So the outputs you see at step *t* are the outputs after the *t*-th clock edge, with step *t*'s inputs still applied. A combinational output (like `Neuron4`'s `out`, which depends on `bias`) reflects those inputs; a registered output shows what was stored on that clock edge.

Hidden tests run several sequences, each from power-on (every register starts at 0).
