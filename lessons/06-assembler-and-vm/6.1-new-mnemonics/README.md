# Lesson 6.1: New mnemonics

**Turn in:** your assembler, extended for Hack-AI, set as `"assembler"` in `toolchain.json` (see the [module README](../README.md)).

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
