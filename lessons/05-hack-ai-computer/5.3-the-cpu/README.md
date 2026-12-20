# Lesson 5.3: The CPU

**Turn in:** `CPUAI.hdl`.

**Allowed parts:** nand2tetris chips (including `ARegister`, `DRegister`, `PC`), your Module 1 to 3 chips, `AIDecode` and `ALUAI`.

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
