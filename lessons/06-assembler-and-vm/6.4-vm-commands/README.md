# Lesson 6.4: VM commands

**Turn in:** your VM translator, extended for Hack-AI, set as `"vm_translator"` in `toolchain.json`.

## The idea

The VM language gets six new commands, one per AI instruction:

| Command | Stack before → after | Result |
| --- | --- | --- |
| `fmul` | x, y → r | r = FMUL(x, y) (y was on top) |
| `relu` | x → r | ReLU(x) |
| `exp` | x → r | eˣ |
| `recip` | x → r | 1/x |
| `rsqrt` | x → r | 1/√x |
| `rand` | → r | the next random number |

Each one translates to a handful of instructions. For example `relu` works on the top of the stack in place:

```
@SP
A=M-1
M=RELU(M)
```

## Test it

The grader translates `AIStack.vm` and freshly generated programs (mixing the new commands with arithmetic and the `temp` segment) with your translator, assembles them with your assembler, runs them with SP = 256 and checks SP, the stack and the `temp` segment. As in the nand2tetris stack tests, a single `.vm` file is translated without bootstrap code. The random-number generator starts from its reset seed, 0xACE1.

```
python3 -m grader 6.4
```
