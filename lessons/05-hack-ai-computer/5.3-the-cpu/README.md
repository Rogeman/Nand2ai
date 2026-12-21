# Lesson 5.3: The CPU

**Turn in:** `CPUAI.hdl`.

**Allowed parts:** nand2tetris chips (including `ARegister`, `DRegister`, `PC`), your Module 1 to 3 chips, `AIDecode` and `ALUAI`.

## Background

**The fetch-execute cycle, extended.** Recall how the Hack CPU works: each clock it reads the instruction the PC points to, decodes it, computes with the ALU, writes the result to A, D or memory, and decides where the PC goes next. Hack-AI doesn't change that loop at all. The new instructions are decoded differently and computed by a different part of the ALU, but they write and jump through exactly the same paths. This is the cheapest way to extend a CPU, and it's how most real ISA extensions work.

```
          ┌────────────── instruction ──────────────┐
          ▼                                         │
     AIDecode ──► control ──► ALUAI ──► A / D / M   │
                               ▲  ▲                 │
                         LFSR ─┘  └─ A, D, M        │
                                                    │
     PC ◄── jump logic ◄── zr, ng ───────────────── ROM
```

**Instructions with side effects.** RAND is different from every other instruction: executing it changes hidden state (it steps the LFSR), so two identical RAND instructions return different values. Real CPUs have such instructions too, for example x86's `RDRAND`, which reads a hardware random-number generator, and `RDTSC`, which reads a cycle counter. They complicate things for compilers, which normally assume that the same calculation gives the same answer.

**Reset and seeding.** On reset, every piece of state needs a known value, or the machine's behaviour would depend on whatever was left in its flip-flops. The PC goes to 0, and the LFSR gets a fixed seed. Software can change the seed by writing to a special address, a small example of a CPU-internal device controlled through the memory map. Fixed reset values are also what make the machine *deterministic*: the same program from reset always produces the same output, random numbers included, which is what the graders rely on.

**Scalar versus matrix.** Notice what got wired *into* the CPU and what didn't. Scalar operations that take one cycle (FMUL, RELU, EXP) became instructions. The matrix unit, which takes ten cycles and has its own buffers, stays outside as a device (next lesson). Real systems draw the same line: CPUs get vector and small matrix instructions, while big matrix engines like GPUs and TPUs sit outside and are driven by commands.

**Compatibility is testable.** The grader reruns the original CPU tests. That is how real chip companies work too: huge suites of old programs must still give bit-identical results on every new processor.

## The idea

Start from your nand2tetris `CPU.hdl`; `CPUAI` has exactly the same pins. Then make three changes.

1. **AI instructions execute like C-instructions.** For an instruction with prefix `110`, the ALU runs in AI mode (`ai=1`, `op` = bits 8..6, `srcD` = bit 9), and the destination bits (5..3) and jump bits (2..0) work exactly as in a C-instruction. The `a` bit (12) still chooses A or M as y.
2. **Prefix `10x` does nothing.** No register or memory is written and the PC just increments.
3. **A random-number generator.** Put an `LFSR16` inside the CPU and feed its output to the ALU's `rnd` input.
   - On `reset`, load the seed 0xACE1.
   - When the program writes to address 24577 (`writeM` = 1 and `addressM` = 24577), load `outM` as the new seed.
   - After every RAND instruction, step it (`next` = 1). So RAND returns the current value, and the next RAND returns the following one.

Check your understanding with the first RAND after a reset: it returns 0xACE1 (−21279), and the second returns 0x5670 (22128).

The grader runs the original-style CPU tests and new ones, comparing `outM`, `writeM`, `addressM` and `pc` after every clock. As in nand2tetris, `outM` only matters when `writeM` is 1.

<details>
<summary>Hint</summary>

Detecting address 24577 = `110 0000 0000 0001`: bits 14, 13 and 0 are 1 and bits 12 to 1 are 0. Split the A register's output into those pieces where you create it (`out[0]=a0, out[1..7]=…`).
</details>

## Test it

```
python3 -m grader 5.3
```
