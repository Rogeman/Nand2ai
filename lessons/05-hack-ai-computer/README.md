# Module 5: The Hack-AI CPU and computer

**Goal:** attach all the new hardware to Hack without breaking a single original program.

You now have every part of an AI accelerator: a fixed-point multiplier, nonlinearities, lookup tables, a random-number source and a matrix unit. This module wires them into the Hack computer. Scalar operations become new instructions; the matrix unit and the model's weights become devices in the memory map, next to the screen and keyboard.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [5.1 Decoding new instructions](5.1-decoding-new-instructions/) | Recognise the `110` prefix and its operations | `AIDecode.hdl` |
| [5.2 The extended ALU](5.2-the-extended-alu/) | The Hack ALU plus FMUL, RELU, EXP, RECIP, RSQRT, RAND | `ALUAI.hdl` |
| [5.3 The CPU](5.3-the-cpu/) | The Hack CPU plus AI instructions and the random-number generator | `CPUAI.hdl` |
| [5.4 Memory map and weights](5.4-memory-map-and-weights/) | RAM, screen, keyboard, weight port and MXU | `MemoryAI.hdl` |
| [5.5 The computer](5.5-the-computer/) | ROM + CPU + memory | `ComputerAI.hdl` |

**You'll understand:** how an accelerator is attached to a general-purpose CPU, and the cost of moving data between them.

## The Hack-AI instruction set

A Hack C-instruction starts with `111`. Hack-AI gives meaning to `110`:

```
bit   15 14 13 12 11 10  9  8  7  6  5  4  3  2  1  0
       1  1  0  a  0  0  u  o  o  o  d  d  d  j  j  j
```

- `ooo` (bits 8 to 6) is the operation, below.
- `a` chooses the y operand as in Hack: 0 = A, 1 = M.
- `u` (bit 9) chooses the input of the one-input operations: 0 = y (A or M), 1 = D.
- `ddd` and `jjj` are the destination and jump bits, exactly as in a C-instruction. Jumps test the result.
- Bits 11 and 10 are 0.

| ooo | Mnemonic (examples) | Result |
| --- | --- | --- |
| 000 | `D=FMUL(D,A)`, `M=FMUL(D,M)` | D × y in Q8.8 (`FMul`) |
| 001 | `D=RELU(D)`, `M=RELU(M)` | ReLU(u) |
| 010 | `D=EXP(D)` | eˣ(u) (`ExpLUT`) |
| 011 | `D=RECIP(D)` | 1/u (`RecipLUT`) |
| 100 | `D=RSQRT(M)` | 1/√u (`RSqrtLUT`) |
| 101 | `D=RAND` | the next random number |
| 110, 111 | (reserved) | 0 |

Prefix `10` (bits 15 and 14 = 1 and 0) is reserved: such instructions do nothing (no write, no jump). Every original Hack program uses only `0` and `111`, so it runs unchanged.

## The memory map

| Address | Device |
| --- | --- |
| 0 – 16383 | RAM |
| 16384 – 24575 | Screen |
| 24576 | Keyboard |
| 24577 | RNG: writing a value seeds the random-number generator |
| 24578 | WADDR: weight ROM address register (read and write) |
| 24579 | WDATA: reads WeightROM\[WADDR\] (read only) |
| 24640 – 24703 | MXU: A at 24640, B at 24656, C at 24672, control at 24688 (write 1 fresh, 2 accumulate; read done) |
| other addresses from 24576 up | read 0, writes ignored |

## Speed

The grader simulates every chip from Modules 1 to 4 with the course's reference versions in this module, so whole programs run in seconds. Your Module 5 chips are simulated from your HDL.
