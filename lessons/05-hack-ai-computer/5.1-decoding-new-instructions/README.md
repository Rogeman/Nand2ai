# Lesson 5.1: Decoding new instructions

**Turn in:** `AIDecode.hdl`.

**Allowed parts:** nand2tetris chips.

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
