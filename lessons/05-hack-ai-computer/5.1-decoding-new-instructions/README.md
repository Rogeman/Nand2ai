# Lesson 5.1: Decoding new instructions

**Turn in:** `AIDecode.hdl`.

**Allowed parts:** nand2tetris chips.

## Background

**An instruction set is a contract.** The instruction set architecture (ISA) is the agreement between hardware and software: which bit patterns mean which operations. Programs, compilers and assemblers are all written against it. Once software exists, changing the meaning of an existing instruction breaks it, so real ISAs grow by *adding* instructions in encodings that were unused, and keep every old one working forever. Intel's x86 has done this for over forty years, from 16-bit 8086 code to today's AI-oriented AMX matrix instructions.

**Extensions for AI.** Almost every modern processor family has added instructions for machine learning:

- **x86:** AVX-512 VNNI (8-bit dot products) and AMX (tile matrix multiply).
- **ARM:** dot-product instructions, SVE, and the SME matrix extension.
- **RISC-V:** the vector extension, plus many custom AI extensions in the encoding space RISC-V reserves for vendors.

Hack-AI does the same thing in miniature. Original Hack only uses instructions starting with `0` (A-instructions) and `111` (C-instructions). The patterns starting with `110` and `10` were spare, so the new instructions move in there, and every nand2tetris program still runs unchanged.

```
 0xxx xxxx xxxx xxxx   A-instruction      (Hack)
 111a cccc ccdd djjj   C-instruction      (Hack)
 110a 00uo oodd djjj   AI instruction     (new)
 10xx xxxx xxxx xxxx   reserved: no-op    (new)
```

**Decoding.** The first thing a CPU does with an instruction is *decode* it: turn the raw bits into control signals ("this is a multiply", "write the result to D", "jump if negative"). In real CPUs the decoder is a significant block of logic, and on x86, with its variable-length instructions, a famously complicated one. Putting all of Hack-AI's decoding questions into one chip keeps the CPU readable, the same reason software engineers keep parsing code separate from the logic that uses it.

**One-hot signals.** The decoder outputs one wire per operation, with at most one of them high at a time. This *one-hot* encoding uses more wires than a 3-bit code, but each consumer can just look at its own wire, with no further decoding. Hardware designers use it constantly for control signals and state machines.

**Reserved means reserved.** Making the unused `10` prefix a guaranteed no-op is a small but real design decision: it leaves room for future extensions without risking that old hardware does something strange with new code.

## The idea

The Hack CPU only ever asks one question about an instruction: is bit 15 set? Hack-AI needs a few more answers, and it's cleaner to compute them in one place. `AIDecode` looks at an instruction and reports:

| Output | Meaning |
| --- | --- |
| `isA` | bit 15 = 0: an A-instruction |
| `isC` | bits 15, 14, 13 = 111: a C-instruction |
| `isAI` | bits 15, 14, 13 = 110: an AI instruction |
| `fmul` `relu` `exp` `recip` `rsqrt` `rand` | `isAI` and bits 8..6 = 0, 1, 2, 3, 4, 5 respectively (one-hot) |
| `srcD` | `isAI` and bit 9 |

For prefix `10x` all outputs are 0, so the CPU will treat it as a no-op. For a C-instruction, the one-hot outputs and `srcD` are 0 even though bits 9 to 6 are set: those bits mean something else there.

See the [module README](../README.md) for the full instruction format.

The grader tries all 65,536 instructions.

<details>
<summary>Hint</summary>

A `DMux8Way` with `in=isAI` and `sel=instruction[6..8]` gives the six one-hot outputs (and two you don't need).
</details>

## Test it

```
python3 -m grader 5.1
```
