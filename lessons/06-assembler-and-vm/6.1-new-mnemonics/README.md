# Lesson 6.1: New mnemonics

**Turn in:** your assembler, extended for Hack-AI, set as `"assembler"` in `toolchain.json` (see the [module README](../README.md)).

## Background

**Hardware nobody can use.** At the end of Part I your computer can multiply in fixed point, compute eˣ and drive a matrix unit, but only if someone writes the raw 16-bit instruction words by hand. Every new piece of hardware goes through this stage. When a chip company adds instructions, the very first software work is teaching the *assembler* (and the disassembler and debugger) to understand them; compilers and libraries come later.

**What an assembler really does.** An assembler is a translator between two notations for the same thing: mnemonics humans can read (`D=EXP(D)`) and the bit patterns the hardware decodes (`1100001010010000`). It also resolves *symbols*, turning names like `LOOP` or `WDATA` into numbers, so programmers don't have to keep track of addresses. Because the mapping from mnemonic to bits is a fixed table, extending it is mostly a matter of adding rows.

```
  D=EXP(D)     ──►  dest = D   (010)
                    comp = EXP(D)  ──► 110 0 00 1 010
                    jump = none (000)
               ──►  110 0 00 1 010 010 000
```

**Predefined symbols as documentation.** Names like `WADDR` and `MXU_CTRL` exist only in the assembler, not in hardware. They're a contract with the programmer: "the weight port lives here". If the memory map ever changed, programs written with symbols would only need re-assembling. Real toolchains do the same with header files and linker scripts that describe each chip's registers.

**Real-world parallels.** When Intel added AVX-512 or Arm added its matrix extension, the GNU and LLVM assemblers got new instruction tables first, then compilers learned to emit them, and only after that did libraries start to use them. Each layer only has to understand the layer directly below it, which is the main lesson of nand2tetris and of this module.

**Testing a translator.** The grader compares your output with known-good machine code, bit for bit, and also tries randomly generated programs. This *differential testing* (compare two implementations on many inputs) is how real compiler and assembler bugs are found.

## The idea

Your nand2tetris assembler translates `D=D+M` into `1111000010010000`. Teach it the AI instructions, using the format from [Module 5](../../05-hack-ai-computer/README.md):

```
110 a 00 u ooo ddd jjj
```

| Mnemonic | ooo | u | a |
| --- | --- | --- | --- |
| `FMUL(D,A)` | 000 | 0 | 0 |
| `FMUL(D,M)` | 000 | 0 | 1 |
| `RELU(A)` · `RELU(M)` · `RELU(D)` | 001 | 0 · 0 · 1 | 0 · 1 · 0 |
| `EXP(…)` | 010 | as RELU | as RELU |
| `RECIP(…)` | 011 | as RELU | as RELU |
| `RSQRT(…)` | 100 | as RELU | as RELU |
| `RAND` | 101 | 0 | 0 |

The new mnemonics go where a `comp` goes, so destinations and jumps work as usual: `M=FMUL(D,M)`, `AD=RELU(D)`, `D=RAND;JLT`.

Worked example: `D=EXP(D)` is `110` `0` `00` `1` `010` `010` `000` = `1100001010010000`.

**New predefined symbols:**

| Symbol | Value | Meaning |
| --- | --- | --- |
| `RNG` | 24577 | write to seed the random-number generator |
| `WADDR` | 24578 | weight ROM address |
| `WDATA` | 24579 | weight ROM data |
| `MXU` | 24640 | MXU tile A (16 words) |
| `MXU_B` | 24656 | MXU tile B |
| `MXU_C` | 24672 | MXU result C |
| `MXU_CTRL` | 24688 | MXU control (write 1 fresh, 2 accumulate; read done) |

Everything from nand2tetris still works: labels, variables from 16 up, `R0` to `R15`, `SCREEN`, `KBD`.

## Test it

`AITest.asm` uses every new mnemonic and symbol; your output must equal `AITest.hack` exactly. The grader also assembles freshly generated programs (with labels, variables, comments and odd spacing) and compares every word.

```
python3 -m grader 6.1
```
